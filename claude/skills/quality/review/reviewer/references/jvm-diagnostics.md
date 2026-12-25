# JVM Diagnostics — commands for measuring a change

The commands of a JDK that a review reaches for, as they are typed. Run them against the built artifact in the
scratch copy. `PID` is the process under measurement (`jcmd -l` lists them), and `ARTIFACT` the jar or class
directory of the change with what it needs on the class path.

## Time and bytes for each call

**Without a library.** After a warm-up of a few seconds, time single calls and read the allocation of the
calling thread; report the median, the 95th and the 99th percentile.

```java
var threads = (com.sun.management.ThreadMXBean) java.lang.management.ManagementFactory.getThreadMXBean();
long[] nanos = new long[runs];
long before = threads.getCurrentThreadAllocatedBytes();
for (int run = 0; run < runs; run++) {
    long start = System.nanoTime();
    sink += operation.get().hashCode();          // use the result, or the call is optimised away
    nanos[run] = System.nanoTime() - start;
}
long bytesPerCall = (threads.getCurrentThreadAllocatedBytes() - before) / runs;
java.util.Arrays.sort(nanos);                    // nanos[runs / 2], nanos[runs * 95 / 100], nanos[runs * 99 / 100]
```

**With JMH**, when its jars are in the local repository, in a directory beside the project. `-o` keeps Maven
offline, so a jar that is not there fails the copy and JMH is advised instead. The benchmark class needs a
package: JMH refuses the default one.

```bash
for a in org.openjdk.jmh:jmh-core:1.37 org.openjdk.jmh:jmh-generator-annprocess:1.37 \
         net.sf.jopt-simple:jopt-simple:5.0.4 org.apache.commons:commons-math3:3.6.1; do
  mvn -o -q dependency:copy -Dartifact=$a -DoutputDirectory=lib
done
javac -cp "lib/*:$ARTIFACT" -processor org.openjdk.jmh.generators.BenchmarkProcessor -d out src/bench/MyBench.java
java -cp "out:lib/*:$ARTIFACT" org.openjdk.jmh.Main MyBench -f 1 -wi 3 -i 5 -prof gc
```

`-prof gc` adds `gc.alloc.rate.norm`, the bytes allocated for each call.

## Where the time goes: Flight Recorder

```bash
java -XX:StartFlightRecording=filename=rec.jfr,settings=profile -cp "$ARTIFACT" Main     # from the start
jcmd PID JFR.start name=review settings=profile duration=30s filename=rec.jfr           # a running process

jfr summary rec.jfr                          # which events were recorded, and how many
jfr view hot-methods rec.jfr                 # the methods at the top of the stack
jfr view allocation-by-class rec.jfr         # also allocation-by-site, thread-allocation
jfr view gc-pauses rec.jfr                   # count, total, median and longest pause
jfr view contention-by-site rec.jfr          # where threads wait for a lock; pinned-threads for virtual threads
jfr view --help                              # every view
jcmd PID JFR.view hot-methods                # the same views from a live process
```

`hot-methods` names the top frame, which is often a library method. The share of samples that have one of the
change's methods anywhere on the stack is the figure to quote:

```bash
jfr print --events jdk.ExecutionSample --stack-depth 64 rec.jfr > samples.txt
awk -v m='Compiler.compile' '/^jdk.ExecutionSample/{t++; if(hit)n++; hit=0} index($0,m){hit=1}
     END{if(hit)n++; printf "%s on the stack in %d of %d samples (%.0f%%)\n", m, n, t, 100*n/t}' samples.txt
```

## Flame graphs: async-profiler

Some JDK builds ship it as `asprof`.

```bash
asprof -d 30 -e cpu -f cpu.html PID          # also -e wall, -e alloc, -e lock
asprof -d 30 -e cpu -o collapsed -f cpu.collapsed PID
awk '{n=$NF; $NF=""; k=split($0,f,";"); c[f[k]]+=n; t+=n}
     END{for(m in c) printf "%5.1f%%  %s\n", 100*c[m]/t, m}' cpu.collapsed | sort -rn | head
```

## A running process, from the command line

| Question | Command |
|---|---|
| What fills the heap | `jcmd PID GC.class_histogram \| head -20` |
| How large the heap is and how full | `jcmd PID GC.heap_info` |
| What holds an object alive | `jcmd PID GC.heap_dump heap.hprof`, read with Eclipse MAT |
| Which threads there are, and a deadlock | `jcmd PID Thread.print`; a deadlock is reported at the end |
| Memory outside the heap | `jcmd PID VM.native_memory summary`, for a process started with `-XX:NativeMemoryTracking=summary` |
| How the collector is doing, each second | `jstat -gcutil PID 1000` |
| The flags in force | `jcmd PID VM.flags` |

## The collector

```bash
java -Xlog:gc*:file=gc.log:time,uptime,level,tags -cp "$ARTIFACT" Main
awk '/Pause/ && match($0,/[0-9.]+ms$/){p=substr($0,RSTART,RLENGTH-2)+0; s+=p; n++; if(p>m)m=p}
     END{printf "%d pauses, %.1f ms in total, longest %.2f ms\n", n, s, m}' gc.log

for gc in Serial Parallel G1 Z; do            # the same loop under each collector, at a small heap
  java -XX:+Use${gc}GC -Xmx128m -cp "$ARTIFACT" Main
done
```

Compare collectors only when the hot path allocates: throughput, time in collection and the slowest call.

## Dependencies between packages

```bash
jdeps -summary "$ARTIFACT"                    # which modules the artifact needs
jdeps -verbose:package "$ARTIFACT" 2>/dev/null |
  awk -v own='app.' '/^   [a-z]/ && $2=="->" && index($3,own)==1 {print $1" "$3}' | sort -u > edges.txt
awk 'NR==FNR{e[$1" "$2]=1; next} ($2" "$1) in e && $1<$2 {print $1" <-> "$2}' edges.txt edges.txt
jdeprscan --release 25 "$ARTIFACT"            # uses of deprecated JDK API
```

The second command lists pairs of the artifact's own packages that depend on each other; `own` is the prefix
they share.
