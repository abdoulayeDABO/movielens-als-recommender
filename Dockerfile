FROM andreper/jupyterlab:4.4.10-spark-3.5.7
RUN pip install --break-system-packages mlflow==3.5.0