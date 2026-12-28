# Add the ncRNA cold-start project to msks2016.github.io

The ready-to-paste Jekyll file is:

```text
website/_projects/ncrna-coldstart-benchmark.md
```

## Option A — GitHub web interface (easiest)

1. Open <https://github.com/msks2016/msks2016.github.io>.
2. Use the branch currently shown in the Pages editor (the screenshot shows `main`). If `_projects/lncrna-in-foods-review.md` is visible there, that is the correct branch.
3. Open the `_projects` folder.
4. Click **Add file → Create new file**.
5. Name it:

```text
ncrna-coldstart-benchmark.md
```

6. Paste the entire contents of `website/_projects/ncrna-coldstart-benchmark.md`.
7. Commit directly to the Pages branch with a message such as:

```text
Add ncRNA cold-start benchmark project
```

8. Wait 1–2 minutes, then open:

```text
https://msks2016.github.io/projects/
```

9. Confirm the new card appears. If it does not, open the file’s front matter and check `order`, `themes` and `featured`.

## Option B — local clone

```bash
git clone https://github.com/msks2016/msks2016.github.io.git
cd msks2016.github.io
cp "/Users/apple/Desktop/DSH/Cold-start generalization in ncRNA–disease association prediction/website/_projects/ncrna-coldstart-benchmark.md" _projects/
git add _projects/ncrna-coldstart-benchmark.md
git commit -m "Add ncRNA cold-start benchmark project"
git push
```

## Front matter used

```yaml
---
title: "Cold-start generalization in ncRNA–disease association prediction"
status: "Completed"
period: "2026"
role: "Benchmark study"
description: "A leakage-free, human-reviewed benchmark showing how popularity, content features and graph models behave under disease-cold evaluation."
order: 4
featured: true
themes: ["noncoding-rna"]
keywords: ["ncRNA", "cold start", "benchmark", "data leakage", "popularity baseline", "GraphSAGE"]
---
```

- `order: 4` avoids collision with the existing review at `order: 3`.
- The theme `noncoding-rna` is the same theme used by the existing lncRNA project.
- The body is exactly 200 words, excluding the Zenodo link.

## If the card does not appear

- Check the Pages build under the repository’s **Actions** tab.
- Confirm the filename ends in `.md` and is inside `_projects/`.
- Compare the front matter with `_projects/lncrna-in-foods-review.md`.
- If the site uses a different collection name, place the file in that collection instead.
