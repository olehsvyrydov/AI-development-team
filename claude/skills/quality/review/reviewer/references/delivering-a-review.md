# Delivering a Review — where findings go and who they are for

A review is delivered **where its reader works**. The author of a change works from the pull request, so the
findings go there: one **review** for each pull request, one **thread** for each finding, on the line it names.
The requester reads the reply, so the verdicts, the links and what waits for them go there.

Read this before writing the first finding down: where a finding goes decides its shape. It holds for every
review, ordinary or deep, of code or of a specification. Where another reference says "the review report",
read the review body for facts of the change, and the reply for assumptions and for what was not checked.

## Where

| Reviewed | Findings | Verdict |
|---|---|---|
| One pull request | one review on it; each finding its own thread on the line it names | the first line of the review body |
| Several pull requests | one review on **each** | on each; the reply lists them with their links |
| A finding that takes two pull requests to see | a thread on the pull request whose diff holds the line; when both do, on the one based on the other's branch, and failing that on the one with the higher number. On the other, a note in the body with the link | |
| A finding that holds for several pull requests alike | in the body of each, under **The change as a whole** | |
| A line the diff does not contain | the review body, under **Outside the diff**, with `file:line` | |
| The change as a whole: its description, its commits, its base branch | the review body, under **The change as a whole** | |
| A branch, a working tree or a folder with no pull request | the reply; and the ticket, where the project keeps tickets | the reply |

With a pull request, the pull request is the record. Where the project keeps tickets, the ticket gets the
verdict and the link. A report file is written in two cases: the requester asked for one, or there is no pull
request and the project keeps its reviews as files. Then it is one file for each change reviewed.

A review changes no file of the branch it reviews. Where a gate result, a ticket or a report file would be a
file on that branch, the reply names what to record, and the author's pass or the owner records it. A gate
result is named by an approving review only.

## To whom

How a thread opens is its address. `/address-review`, the author's pass, sorts threads by these openers, so
a thread that opens with the wrong one is acted on by the wrong reader.

| Addressee | Gets | Opens with |
|---|---|---|
| **Author**: whoever changes the branch | a defect, with the check that closes it | `🚫 BLOCKING`, `⚠️ WARNING`, `💡 SUGGESTION`, `📝 NIT` |
| Author | a question that the code or the specification answers: what this does, why it is so | `❓ QUESTION` |
| **Owner**: whoever decides what is built; the requester, unless the repository names somebody else | a decision: a behaviour, the scope, what the specification says, a risk to accept, the licence | `❓ QUESTION (owner)` |
| Owner | an act only the owner can do: a base branch to change, a setting, an order of merging. It states the act and what happens without it | `❓ QUESTION (owner)`, in the body |
| A named person on a team | a question only that person can answer, such as the code owner of a path | `❓ QUESTION (@login)`, a real login of that repository |

The first line of a thread or of a body item is the mark, then in bold the word and the finding:
`⚠️ **WARNING: a deny is skipped when …**`, `❓ **QUESTION (owner): should the base be the default branch?**`.
A session that cannot write the mark writes the word alone; the author's pass reads either.

- **Author or owner?** When reading the code and the specification settles it, the author: and a question
  that reading has settled is no longer asked. When the answer changes what is specified or accepted, the
  owner, also where the author has an opinion.
- **Something is wrong today, whichever way the owner chooses**: a finding for the author. When its repair
  needs a decision, its last line, after the closing check, reads "Needs the owner: …" and names the choice;
  the author's pass hands it over. It counts for the verdict with its own label.
- **Nothing is wrong until somebody chooses**: a question for the owner. It states the choices and what each
  costs, and says that nothing changes on it until it is answered.
- An addressee is a part somebody plays in the pull request. The name of a role, a persona, an agent or a
  model appears in nothing that is posted.
- One account often posts for author, reviewer and owner, and it is notified of nothing. The reply therefore
  lists **what waits for the owner**, each with its link: every owner question and every "Needs the owner"
  line. Where the owner is somebody else than the requester, the list says so.

## The verdict

The first line of the body names the commit and the verdict: `## Review of 1a2b3c4: changes requested`. Take
the first row that fits.

| Verdict | When | `event` |
|---|---|---|
| **Changes requested** | a blocking finding or a warning is open, here or in an unanswered thread of another reviewer | `REQUEST_CHANGES` |
| **Needs the owner** | none of those, and an owner question has to be answered before the change can land as it is | `COMMENT` |
| **Approved with suggestions** | none of those, and a suggestion, a nit or another question is open | `APPROVE` |
| **Approved** | nothing is open | `APPROVE` |

An owner question about whether or where the change lands, such as a base that is merged already, has to be
answered before the change can land: with nothing else open it gives **Needs the owner**. An unanswered thread
of another reviewer counts as that reviewer labelled it.

The host refuses `APPROVE` and `REQUEST_CHANGES` on a pull request that the posting account opened
(HTTP 422). Post `COMMENT` there; the first line carries the verdict.

## The shape of what is posted

A thread stands alone: its reader has the pull request and nothing else.

```markdown
⚠️ **WARNING: a deny is skipped when the resolver reports a name in another spelling**

What is wrong and who can trigger it, with the reproduction or the figures.

**Smallest fix.** …

**Closed when** a test with such a resolver gets a denial, and fails when the new check is removed.
```

- **A defect** has all four parts. The closing check is a test that fails today, a figure with the bound it
  must meet, or for text the sentence as it should read; a defect that ends with "Needs the owner" gives one
  for each choice. A suggestion or a nit may end after the second part.
- **A question** has its first line, what raised it, and for the owner the choices with their cost; for text,
  the sentence each choice would give. It has no closing check.
- **The body**, after the verdict line, under `###` headings: **Checks** (each gate run on the change, its
  command and its result); **The change as a whole**; **Outside the diff**; **Seen with another pull
  request**; then `✅ PRAISE` or a note, one line each. A finding in the body has the same first line and parts
  as a thread. A heading with nothing under it is left out. A deep review adds its own headings: what held,
  the baseline, and what the closing round tracks.
- A note about another pull request asks for nothing here: "Seen with #12: <link of the thread>. Nothing
  changes in this pull request."
- Open threads of other reviewers, automatic ones included, are named by their count under **The change as a
  whole** and not repeated.
- A candidate is posted as a finding when its wrong outcome was reproduced, or traced line by line through
  the code or the text. A suspicion short of that is listed in the reply, with its `file:line`, under what
  was not checked.
- Everything posted states facts of the change. The versions of the reviewer's tools, its plan and its advice
  stay in the reply.

## Steps

Each block of commands runs in one shell call, from the checkout, with `N` set to the number of the pull
request and `W` to a working directory for it outside the repository.

1. **Before reviewing, read what each pull request already has**, and note its head.

   ```bash
   N=12; W=/path/to/scratch/pr-$N; mkdir -p "$W"
   read -r STATE HEAD BASE AUTHOR < <(gh pr view $N --json state,headRefOid,baseRefName,author \
     --jq '"\(.state) \(.headRefOid) \(.baseRefName) \(.author.login)"'); echo "$STATE $HEAD $BASE $AUTHOR"
   gh api --paginate "repos/{owner}/{repo}/pulls/$N/reviews" --jq '.[] | "\(.user.login) \(.state) \(.commit_id[0:7]) \(.submitted_at) \(.body | split("\n")[0])"'
   gh api user --jq .login                                   # the account that will post
   gh repo view --json viewerPermission --jq .viewerPermission
   ```

   The open threads with their whole conversation come from the query in step 2 of `/address-review`.

   - A pull request that is closed or merged gets no review: say so in the reply.
   - **A review of this same head exists**: the review plan has said so. When the requester asks for a second
     look, add what is new, repeat no thread that is open, and keep the verdict that still stands. On a new
     head the review is a later round.
   - **May it be posted?** With `ADMIN`, `MAINTAIN` or `WRITE` the request to review is the go-ahead. With
     `TRIAGE`, `READ` or nothing the repository is somebody else's: show the review and ask first. With no client or
     no login, say so, give the review in the reply under one heading for each pull request, and ask how it
     should be delivered.
2. **Group the findings by pull request**, as the first table says.
   *Done when* every finding has a pull request and either a line of that diff or a place in the body.
3. **Check every line against the diff.** The host takes a thread only on a line of the diff, and one line
   that is not there fails the whole call.

   ```bash
   N=12; W=/path/to/scratch/pr-$N
   gh pr diff $N | awk '
     /^@@ /{ split($2,o,","); split($3,n,","); ol=substr(o[1],2)+0; nl=substr(n[1],2)+0
             orem=(o[2]==""?1:o[2]+0); nrem=(n[2]==""?1:n[2]+0); next }
     orem>0 || nrem>0 { c=substr($0,1,1)
             if (c=="+") {print f":R:"nl; nl++; nrem--}
             else if (c=="-") {print f":L:"ol; ol++; orem--}
             else if (c==" " || c=="") {print f":R:"nl; print f":L:"ol; nl++; ol++; nrem--; orem--}
             next }
     /^--- /{ g=substr($0,5); sub(/\t$/,"",g); sub(/^a\//,"",g); next }
     /^\+\+\+ /{ f=substr($0,5); sub(/\t$/,"",f); sub(/^b\//,"",f); if (f=="/dev/null") f=g; next }
   ' > "$W/lines.txt"
   grep -c '^src/app/Guard.java:R:42$' "$W/lines.txt"        # 1: a thread may name this line
   ```

   The list holds both sides of the diff: `path:R:n` is line `n` of the new file, `path:L:n` line `n` of the
   old one. A finding on a line the change removes is a thread too, with `"side": "LEFT"` and its `L` number.
   A finding whose line is not listed on either side goes under **Outside the diff**.
4. **Build the payload** with a JSON tool: bodies hold quotes and line breaks.

   ```bash
   N=12; W=/path/to/scratch/pr-$N; EVENT=COMMENT
   HEAD=$(gh pr view $N --json headRefOid --jq .headRefOid)  # still the head that was reviewed?
   jq -n --rawfile b "$W/thread-1.md" '{path: "src/app/Guard.java", line: 42, side: "RIGHT", body: $b}' > "$W/thread-1.json"
   ls "$W"/thread-*.json >/dev/null 2>&1 && jq -s . "$W"/thread-*.json > "$W/threads.json" || echo '[]' > "$W/threads.json"
   jq -n --arg sha "$HEAD" --arg event "$EVENT" --rawfile body "$W/body.md" --slurpfile threads "$W/threads.json" \
     '{commit_id: $sha, event: $event, body: $body, comments: $threads[0]}' > "$W/review.json"
   ```

   Add `start_line` to a thread for a range. When the head has moved since step 1, check the findings on the
   new head before posting.
5. **Post**, one pull request after the other, and the pull request that holds a thread before the one whose
   body links to it.

   ```bash
   N=12; W=/path/to/scratch/pr-$N
   read -r ID URL < <(gh api -X POST "repos/{owner}/{repo}/pulls/$N/reviews" --input "$W/review.json" --jq '"\(.id) \(.html_url)"'); echo "$URL"
   gh api --paginate "repos/{owner}/{repo}/pulls/$N/reviews/$ID/comments" --jq '.[] | "\(.html_url) \(.path) \(.body | split("\n")[0])"'
   ```

   The second call lists the threads this review started, each with its link.
   *Done when* it lists as many as `threads.json` holds. A call that fails has posted nothing: correct the
   payload and send it again before going on to the next pull request.
6. **Reply to the requester**, in this order:
   - for each pull request, the verdict and the link of its review, with its findings by count and label;
   - what waits for the owner, with links;
   - what held, in a line, and what the review could not check, with the candidates from reading alone;
   - for an approval, the gate result to record where the project keeps a ledger;
   - what the session ran on, and the toolkit advice.

Another host takes the same shape: one discussion for each finding at its line and one note for the body, for
example `glab api projects/:id/merge_requests/:iid/discussions`.

## With no pull request

The reply is the delivery. It opens with the same first line, the verdict and the commit that was read
(`git rev-parse --short HEAD`), then the checks that were run, then each finding in the shape of a thread with
its `file:line` on the line under the bold one, then the parts of step 6 with `file:line` where a link would
be.

- Read what is checked out. When the request names another branch, read a copy of it:
  `mkdir -p "$W" && git archive BRANCH PATH | tar -x -C "$W"`.
- Where the project names a place for tickets or for reviews, in its workflow file or its instructions, the
  verdict and a pointer go there too. Where it names none, the reply is all there is.
- The author is whoever changes the text or the code next; with one person in every part, address by part.
- An open pull request that changes the files under review is named in the reply, because its head may
  already differ from what was read:

  ```bash
  gh pr list --state open --json number,files --jq '.[] | select(any(.files[]; .path | startswith("PATH"))) | "#\(.number)"'
  ```

## Later rounds

A later round posts a new review on the new head. The threads of an earlier round belong to the author, who
replies to each and resolves it, as the `pull-request` skill describes.
