# Git and visual review

Git is the version history for your designs. Open your repository as a [project folder](./projects.md) and Compound Design keeps each design in `designs/<name>/` as readable files. You commit, branch, merge and push them the way you do code. Compound Design can create and switch branches for you and otherwise only reads Git.

Designs outside a project save in your library and have undo, but no history.

To see the version control tour, press `⌘K` and choose **Show version control tour**.

## See and restore commits

Open **History** in a design.

- The first row says whether the design has uncommitted changes and which branch is checked out. Use the split view icon to see what changed since the last commit.
- Below it are the commits that touched this design, newest first, up to 200. The split view icon shows what a commit changed. Use the arrow keys to move between affected frames and Escape to close.
- A dot beside a design's name, on Home and in the design picker, means it has uncommitted changes.
- **Restore** puts the design back as it was in that commit. Git shows the result as an uncommitted change, so you can commit it or discard it. If you had uncommitted edits, Compound Design first keeps them as a separate design named "\<name> (unsaved edits)" in the **Library**.

History follows a design when its folder is renamed. The design keeps its current name after a restore.

![Compound Design comparing a shared color change on the checkout screen](./images/git-compare.png)

## Work on a branch

Click the branch at the top of the editor to switch, or use your Git client. Compound Design lists the 20 most recent branches, writes pending edits to the files first, and shows Git's reason if a switch would overwrite uncommitted changes. The switch applies to the whole checkout, code included. The canvas follows the files. If the other branch doesn't have a design, the project hides it until the files return.

To try an idea, choose **New Branch…** in the same menu. It starts from where you are and takes uncommitted changes along. To drop it, discard the changes in Git.

Each top-level frame is its own file and shared styles are in one place, so two branches that changed different frames usually merge without a conflict.

### Resolve a conflict

When a merge, rebase or cherry-pick leaves a conflict in a design, open **History** and choose **Resolve…**. Compound Design merges the two versions layer by layer, so changes to different properties both stay. If both sides changed the same thing, you see the design each way and keep one. If the versions can't be combined, the side you keep replaces the whole design.

Compound Design writes the result to the design's files. Stage and commit it in Git to finish the merge. Conflicts from `git stash pop` need to be resolved in the files.

## Work with an agent

An agent with access to your repository uses Git directly. Call `context` with `{"op":"listDesigns"}` to find each project design’s `files` folder.

For parallel work in separate worktrees, give each its own library:

```sh
export COMPOUND_DESIGN_DATA_DIR="$(mktemp -d)"
compound-design project open "$PWD"
compound-design mcp --stdio
```

`compound-design project sync` writes and reads all project files once, which is useful just before a commit.

## Compare a pull request

Run from the repository root with both commits and their history available.

```sh
compound-design git diff origin/main HEAD /tmp/design-review.html
```

Open the resulting HTML file locally. It compares committed designs under `designs/` since the merge base, including new and removed frames. The report embeds its images and flags unavailable external images. Use a fresh output path each time. This command leaves the checkout and the Compound Design library alone.

Use the local command above for the 2.0 branch. The [design review workflow](../.github/workflows/design-review.yml) is a reference for automation. Check the repository, renderer revision and permissions before enabling it on a remote.

## Move older checkpoints

Earlier releases wrote chosen versions to `design/<id>/`. The files have the same format. Move each folder, then open the project in Compound Design:

```sh
mkdir -p designs
git mv design/design_8ca5 designs/checkout
```

Open drafts from earlier releases become designs in your **Library**, such as "Checkout (draft: Dark)". Versions saved inside earlier releases no longer appear. The old data stays untouched in `compound-design.db`.
