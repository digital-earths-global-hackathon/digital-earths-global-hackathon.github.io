# Contributing 

This repository is just for editing the page. The finished version is served at https://hk25.km-scale.org/planning/. The GitHub Pages site at https://digital-earths-global-hackathon.github.io/planning/ only forwards each page to the matching page there: after rendering, `scripts/redirect_stubs.py` (a Quarto post-render hook) replaces every HTML page with a forwarding stub.

## Quarto

The web pages are built using [quarto](https://quarto.org). See [their Get Started section](https://quarto.org/docs/get-started/) and the [guide](https://quarto.org/docs/guide/) for hints on usage.

As quarto uses markdown, you can use pretty much any online pad, for prototyping of simple texts / bullet lists / ... with a live preview.

## Github.com and branches

To add to the repo, you can [create a fork of this repository](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks), edit there, and then [make a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request-from-a-fork).

Once the changes are merged into the `main` branch, the CI will run, and update the `gh-pages` branch to contain the new web page, which will then be served on the public URL.

## Adding pages and sections

To add a page, simply create a `.md` file with your desired content.
