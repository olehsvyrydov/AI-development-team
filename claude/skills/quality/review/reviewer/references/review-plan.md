# The Review Plan — a quick pass that decides how the review is run

Before the expensive work, a **quick pass** over the change decides four things: the shape of the review, the
model and the effort it deserves, what will be checked with what, and what is missing and worth adding. The
pass only reads: the description, the commits, the files with their sizes, the host's check result, and a skim
of the diff. It ends with a **plan** shown to the requester. Every review starts with it; for an ordinary
review the plan is a few lines.

## The quick pass

Each block of commands runs in one shell call, from the checkout, with `N` set to the number of the pull
request: a shell that forgets variables between calls leaves `$BASE` and `$HEAD` empty, and an empty one makes
a check answer wrongly without an error.

1. **Frame the change.**

   ```bash
   N=12
   read -r STATE HEAD BASE AUTHOR < <(gh pr view $N --json state,headRefOid,baseRefName,author \
     --jq '"\(.state) \(.headRefOid) \(.baseRefName) \(.author.login)"'); echo "$STATE $HEAD $BASE $AUTHOR"
   gh pr view $N --json title,commits,files --jq '"\(.title)\n\(.commits | map(.messageHeadline) | join("; "))\n\(.files | map("\(.additions)+ \(.deletions)- \(.path)") | join("\n"))"'
   gh pr diff $N --name-only | awk -F/ '{d=$1; if(NF>2) d=$1"/"$2; n[d]++} END{for(d in n) print n[d], d}' | sort -rn
   gh pr checks $N                                                    # what the host ran on this head
   gh api "repos/{owner}/{repo}/compare/$BASE...$HEAD" --jq '"behind \(.behind_by), ahead \(.ahead_by)"'
   DEFAULT=$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)
   [ "$BASE" = "$DEFAULT" ] || gh api "repos/{owner}/{repo}/compare/$DEFAULT...$BASE" \
     --jq '"the base has \(.ahead_by) commit(s) the default branch lacks"'   # 0: the base is merged already
   gh api --paginate "repos/{owner}/{repo}/pulls/$N/reviews" --jq '.[] | "\(.user.login) \(.state) \(.commit_id[0:7]) \(.submitted_at) \(.body | split("\n")[0])"'
   echo "open threads: $(gh api graphql --paginate -F owner='{owner}' -F repo='{repo}' -F number=$N -f query='query($owner:String!,$repo:String!,$number:Int!,$endCursor:String){repository(owner:$owner,name:$repo){pullRequest(number:$number){reviewThreads(first:100,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{isResolved}}}}}' \
     --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not) | 1' | wc -l)"
   ```

   - **A base that is merged already**, or that is not where the description says the change lands, goes into
     the plan and into the review as a question for the owner. A head that is behind its base is a fact for
     the plan; it becomes a finding only when the merge does not build.
   - **A head that already has a review whose first line is a verdict, and has not moved since**, is not
     reviewed again: say so in the plan with the date and the count of its open threads, and go on to the
     other pull requests. Review it again only when the requester asks for a second look.
   - With no pull request, frame from the checkout: `git rev-parse --short HEAD`, `git status -sb`, and the
     size of the folder with `git ls-files DIR | wc -l`.

   *Done when* you can state the head, the base, the size by directory, the host's result and the earlier
   rounds.
2. **Choose the shape.** The `review-tier` skill classifies by paths and symbols. Take the first row that fits:

   | The pull request | Shape |
   |---|---|
   | is closed or merged | **not reviewed** |
   | has a review of this same head whose first line is a verdict | **not reviewed again**, unless the requester asks for a second look |
   | has such a review of an earlier head | **closing round**, as `deep-review.md` bounds it |
   | is specification text others will build to | **specification review**, with `spec-review.md`: such text is never lint only |
   | touches a high-consequence surface (`FULL`), or the requester asks for a deep review | **deep**, with `deep-review.md` |
   | is ordinary feature code (`TARGETED`) | **ordinary** |
   | can change no behaviour (`LINT_ONLY`, `SKIP`) | **lint only** |

   Specification text beside code gets the specification review for the text, and the code takes the row
   below that fits it. A specification review goes as deep as a deep review when its text specifies a
   high-consequence surface or the requester asks for one, and as an ordinary review otherwise.

3. **Choose what to check** from what the change has:

   | The change has | It calls for |
   |---|---|
   | input from another party: a request, a file, a stored record, a peer | security, with `lens-security.md` |
   | work on every call, or a path the specification calls hot or gives a budget for | performance and memory, with `lens-algorithms-concurrency.md` |
   | state reached from more than one thread | the second half of that lens; a race detector or a stress run |
   | a refusal, a limit, a restriction | mutation of the enforcing lines; each refusal beside its symbol and its test |
   | a public interface, or a port that others implement | documentation, usability, modularity, with `lens-design.md` |
   | native code, `unsafe`, or a call into another language | memory safety and undefined behaviour under the sanitizers, with `c-cpp-review.md` or the Rust skill's `rust-review.md`, and `native-diagnostics.md` |
   | a user interface, or JavaScript on a server | what reaches the page, states, accessibility, a speed budget, the event loop, with `lens-frontend.md` |
   | a stored or wire format, an identifier | compatibility: what reads old data, and what an older instance does with new |
   | a setting | configuration |
   | a build, lock or workflow file; a new dependency | buildability; known vulnerabilities and licences, with the dependency section of the stack's diagnostics reference |
   | anything | the project's gates, conformance, coverage of each changed class |

4. **Take stock** of tools and sources with the inventory of `review-toolbox.md`. A host's check that is red
   or missing goes into the plan; once the plan is shown, the gates are the first thing run. Where a check
   rests on knowledge the review lacks, `asking-for-knowledge.md` says where to look and when to ask another
   agent.
5. **Suggest the run**: the model and the effort, below.
6. **Show the plan**, then go on or stop as the last section says.

## The model and the effort

A review is often the last check: nothing after it tells a weak review from a strong one. The `model-selection`
skill has the test. The **tiers** are the client's most capable model, the one below it, and its fastest; the
**effort** is low, medium, high, or the highest the client offers. Suggest two grades and say what the second
one buys.

| The change | Good enough | Most effective |
|---|---|---|
| Can change no behaviour: documentation, comments, formatting, generated files | the fastest model, low effort | the same |
| Feature code off any high-consequence surface | the middle model, medium effort | the most capable model, high effort: it finds the consequence two files away |
| A high-consequence surface: access, money, destruction of data, a migration, concurrency, a contract others build on; or a specification of one | the most capable model, high effort | the most capable model at the highest effort, with cheaper agents reading for breadth and an independent check of every blocking claim |
| Another specification others will build to | the most capable model, high effort | the same at the highest effort |
| A closing round | the grade of the round it closes for reading the fix commits; the gates and the closing checks are mechanical and need no grade | the same |

- **Size moves the grade up, structure before scale.** A diff too large to read attentively in one context is
  split by module first, each part read on its own, and the findings checked together.
- **Say what this session runs on**, in the words the session gives: its model, and its effort when that is
  stated. A session that does not state one of them is not below the grade for that reason, and neither is
  one that gives its effort in other words than these, such as a number: report it as given.
- The most effective grade may spend several agents. Start them only after the requester takes that grade.

## The plan

One plan for the request. Several pull requests get a block each, and the lines that are the same for all,
such as the session and the run, are written once at the end. The set-up of an advised addition waits for the
toolkit advice at the end of the review, unless the review stops for that tool.

```markdown
**Review plan for #N at <short sha>**: <size>; <what the change is, in a clause>
- **Shape:** <the shape>, because <the row that decided>
- **Run:** good enough is <tier, effort>; most effective is <tier, effort>, which adds <what>
- **Checks:** <one line each: what is checked, with which tool or source>
- **Left out:** <what, and why>
- **About the change as a whole:** <a merged base, a red or missing check of the host, earlier rounds>
- **Knowledge:** <what will be read or asked: a reference of the plugin, a source, one question to an agent>
- **Advised additions:** <tool or source>: <what it would add to this review>
- **Asked for and not possible here:** <what, and what would make it possible>

**This session:** <model, effort>
```

A line with nothing to say is left out. A review with no pull request names its path in place of `#N`.

## Go on, or stop

Go on with what is at hand. Stop and ask once, in two cases:

1. **Something the requester asked for by name cannot be answered at all** with what is at hand: a dimension,
   a check or a tool. Evidence in part is no reason to stop: go on, and say what is missing.
2. **The session is below the good-enough grade**, by what it states.

One question covers the whole request and gives the choices with what each costs; one choice is always to go
on as things are. A stop holds back only the pull requests it concerns.

- A named tool that is missing has among its choices fetching it, the nearest tool at hand that answers the
  same question, and, where it needs a server, starting that server.
- A session below the grade has among its choices running the review again on the suggested model and effort,
  which the requester sets in the client, and running it in an agent started on them.
