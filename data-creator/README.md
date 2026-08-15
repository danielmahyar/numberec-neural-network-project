# Data Creator

A simple GUI tool for drawing 28x28 images of handwritten digits and saving them as BMP files for dataset generation.

## Features

- 100x100 grid of black cells
- Draw and erase tools
- Undo / Redo / Clear
- Save as 100x100 pixel 24-bit BMP
- Organized output by digit label

## Dependencies

- Python 3.14 (or your system Python)
- Tkinter (`python-tk@3.14` when using Homebrew Python)

## Installation

If you are using Homebrew Python 3.14, Tkinter is not bundled by default. Install it with:

```bash
brew install python-tk@3.14
```

To verify Tkinter is available:

```bash
python3 -c "import tkinter; print('OK')"
```

## Running

From the project root:

```bash
./data-creator/run.sh
```

Or directly inside the folder:

```bash
cd data-creator
./run.sh
```

## Output

Saved BMP files are placed under:

```
output/{digit}/{uuid}+{digit}.bmp
```

Example:

```
output/7/a1b2c3d4-1234-5678-90ab-cdef12345678+7.bmp
```
