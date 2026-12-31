# PRISM · Measuring intelligence

MINDLAB · Phase two · Shiraz University

How many examples does it take to learn a visual rule? PRISM compares people, a Python program and a chatbot on 15 grid puzzles.

## Take part

[Open the study](https://ashkaanyazdani-collab.github.io/MINDLAB/)

Use a browser, preferably on a computer. Try the practice puzzle before starting the timer. Solve the puzzles independently, without looking at the source. When finished, choose **Download JSON** and return the file privately to the study organizer. The page does not submit answers automatically. Keep your results out of public issues and pull requests.

## Run the Python demo

The example uses a separate grid outside the study. Run the following in this directory with Python 3.11 or newer. It uses only the standard library.

```bash
python demo.py
```

The solver searches single transformations and ordered pairs. It requests up to three examples to resolve competing predictions and abstains if no program matches.

## Study design

Each correct grid earns 100 divided by the square root of the number of examples viewed. Other answers receive zero. We also compare exact accuracy, timing and examples viewed. Human timing includes drawing and chatbot timing includes manual transfer.

The [standalone study page](../../docs/index.html) contains the examples and test inputs. Answer keys, the scoring dashboard and individual records are kept separate during collection.
