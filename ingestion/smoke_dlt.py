import os
import dlt

user, pwd = os.environ["MYSQL_USER"], os.environ["MYSQL_PASSWORD"]
os.environ["DESTINATION__SQLALCHEMY__CREDENTIALS"] = f"mysql+pymysql://{user}:{pwd}@127.0.0.1:3306/raw"

pipeline = dlt.pipeline(pipeline_name="smoke", destination="sqlalchemy", dataset_name="raw")
info = pipeline.run([{"id": 1, "msg": "bonjour"}, {"id": 2, "msg": "MySQL"}], table_name="smoke_test")
print(info)