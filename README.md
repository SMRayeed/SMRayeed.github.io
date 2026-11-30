# smrayeed.github.io

Personal research website of S M Rayeed. Static HTML, served by GitHub Pages from `main`.

## Updating the CV

The site links to `cv.pdf` in the repository root. To update it, replace the file and push:

```bash
cp ~/path/to/new_cv.pdf ~/site-repo/cv.pdf
cd ~/site-repo && git pull && git add cv.pdf && git commit -m "Update CV" && git push origin main
```

The site deploy command never touches `cv.pdf`.

## Google Scholar statistics

`.github/workflows/scholar.yml` runs `scripts/update_scholar.py` every day. It writes `data/scholar.json`,
which the publications page reads. To refresh by hand, open the repository's Actions tab, pick
"Update Google Scholar stats" and click "Run workflow", or run `python3 scripts/update_scholar.py` locally and push.

## Folders kept between deploys

`cv.pdf`, `data/`, and the `demo/` folders inside project pages are generated or replaced in the repo itself.
The site zip never contains them.
