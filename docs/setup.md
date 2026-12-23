# Setup

1. Log in to Kaggle and accept the rules on the [competition page](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations)
2. From the Data tab, download `transactions_train.csv` and `articles.csv`
3. Unzip both into a folder named `data`
4. Run:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 run.py
```

The report and charts are saved in `results/`.

To test the code without the download, run `python3 run.py --fake`. It uses small generated files and saves to a separate folder.
