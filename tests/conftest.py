import os

# testi uporabljajo bazo v pomnilniku, da ne pokvarijo prave baze
os.environ["DATABASE_URL"] = "sqlite://"
