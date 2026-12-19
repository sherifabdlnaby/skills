# Answering review comments

1. Read every comment of the round in one GraphQL query (`reviewThreads` with ids, `isResolved` and bodies) before you act on any. A question deserves an answer from the code or the docs, so look it
   up.
2. Commit and push the fixes.
3. Reply to every comment, the ones you push back on too, **in its thread** (`addPullRequestReviewThreadReply`). `gh pr comment` leaves the thread looking unanswered; use it only for one summary of
   the round. Every reply carries the AI disclosure line (the **ai-disclosure** skill).
4. Resolve each thread whose fix is pushed. Leave a thread you pushed back on open for the reviewer.
5. Ask each person for a new review, also the one you pushed back on: `gh pr edit <num> --add-reviewer <login>`. Bots come back on their own.

Replies and resolves go in one aliased mutation, passed as a file (`gh api graphql -F query=@round.graphql`). It is not atomic: read `errors[].path` to see what landed.
A thread reply takes no picture: put it in a PR comment with `--attach` ([`pr.md#attach-a-picture-or-a-video`](./pr.md#attach-a-picture-or-a-video)), and link to that.
