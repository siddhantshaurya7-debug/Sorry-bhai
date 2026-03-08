# Sorry-bhai

## AI Maths Solving

A tiny Python utility that interprets simple natural-language math prompts and
solves them using a built-in safe expression parser.

### Supported prompts
- `solve x**2 - 5*x + 6 = 0`
- `differentiate x**3`
- `integrate 2*x`
- direct expressions, e.g. `2*(3+4)`

### Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run
```bash
python app/math_solver.py
```

### Run tests
```bash
python -m unittest discover -s tests -v
```
