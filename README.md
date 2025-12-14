# CLI Quiz Application

A Python-based CLI quiz app with `rich` UI.

## Installation
1. Install Python 3.x
2. Install dependencies:
   ```bash
   pip install rich
   ```

## Usage
Run the application:
```bash
python main.py
```

## Features
- Multiple subjects (add files named `soal_<subject>.txt`)
- High score tracking
- Visual interface

## Adding Questions
Create a text file `soal_subjectname.txt`.
Format per line:
`Question Text||Correct Answer,Wrong1,Wrong2,Wrong3`
