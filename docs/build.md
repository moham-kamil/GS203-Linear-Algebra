# Build and verify GS203

Set up Python 3.12 and a virtual environment. Ubuntu/Debian rendering dependencies:

```sh
sudo apt-get install build-essential pkg-config libcairo2-dev libpango1.0-dev \
  ffmpeg dvisvgm texlive-latex-extra texlive-fonts-recommended texlive-science fonts-dejavu-core
python -m pip install -r course/requirements.txt
```

Run from the repository root:

```sh
python coursectl.py build 2-2 --section pivot_row_column
python coursectl.py build 5-2 --section two_by_two --mode slides
```

Use `--profile 720p` or `--profile final` for 720p30 or 1080p60. Omit
`--section` for a full lecture. Pass `all` to build the full course.
Move or remove an existing generated build directory before repeating the same
command. The output directory is printed on completion.

For an interactive deck use `manim-slides present` with the scene name listed in
`lectures.json`. Full decks use the generated `slides/` directory. Partial
decks use `slides_review/`; select that directory with the player's folder
option. Keep the deck together with its generated clips.

Run `python tools/check_course.py` to import all registered scenes without rendering.

The two repository previews were decoded and inspected independently of the
full course. The local math-bearing render used Tectonic and Poppler for
LaTeX-to-SVG; native compiler parity and complete course video exports are
outside this verification.

## Fonts

To opt into the original typography, obtain the files from the publisher and
place the regular and bold display font files in `course/assets/` as
`thmanyahserifdisplay-Regular.otf` and `thmanyahserifdisplay-Bold.otf`.
You may set `GS203_FONT` to another installed family for the public build.
