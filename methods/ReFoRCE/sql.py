import sqlite3
import io
import csv
from utils import hard_cut
from google.cloud import bigquery
from google.oauth2 import service_account
import snowflake.connector
import json
import pandas as pd
from func_timeout import func_timeout, FunctionTimedOut
import threading

class SqlEnv:
    def __init__(self):
        self.conns = {}
        self.local = threading.local()

    def get_rows(self, cursor, max_len):
        rows = []
        current_len = 0
        for row in cursor:
            row_str = str(row)
            rows.append(row)
            if current_len + len(row_str) > max_len:
                break
            current_len += len(row_str)
        return rows

    def get_csv(self, columns, rows):
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(columns)
        writer.writerows(rows)
        csv_content = output.getvalue()
        output.close()
        return csv_content

    def start_db_sqlite(self, sqlite_path):
        if sqlite_path not in self.conns:
            uri = f"file:{sqlite_path}?mode=ro"
            conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
            self.conns[sqlite_path] = conn
            # print(f"sqlite_path: {sqlite_path}, (self.conns): {self.conns.keys()}")

    def _get_sqlite_conn(self, sqlite_path):
        if not hasattr(self.local, "conns"):
            self.local.conns = {}
        if sqlite_path not in self.local.conns:
            uri = f"file:{sqlite_path}?mode=ro"
            self.local.conns[sqlite_path] = sqlite3.connect(uri, uri=True)
        return self.local.conns[sqlite_path]

    def start_db_sf(self, ex_id):
        if ex_id not in self.conns.keys():
            snowflake_credential = json.load(open("./snowflake_credential.json"))
            self.conns[ex_id] = snowflake.connector.connect(**snowflake_credential)

    def close_db(self):
        # print("Close DB")
        for key, conn in list(self.conns.items()):
            try:
                if conn:
                    conn.close()
                    # print(f"Connection {key} closed.")
                    del self.conns[key]
            except Exception as e:
                print(f"When closing DB for {key}: {e}")

    def close_conn(self, ex_id):
        if ex_id in self.conns:
            try:
                self.conns[ex_id].close()
                del self.conns[ex_id]
            except Exception as e:
                print(f"When closing connection for {ex_id}: {e}")

    def exec_sql_sqlite(self, sql_query, save_path=None, max_len=30000, sqlite_path=None):
        conn = self._get_sqlite_conn(sqlite_path)
        cursor = conn.cursor()
        # cursor = self.conns[sqlite_path].cursor()

        try:
            cursor.execute(sql_query)
            column_info = cursor.description
            rows = self.get_rows(cursor, max_len)
            columns = [desc[0] for desc in column_info]
        except Exception as e:
            return "##ERROR##"+str(e)
        finally:
            try:
                cursor.close()
            except Exception as e:
                print("Failed to close cursor:", e)

        if not rows:
            return "No data found for the specified query.\n"
        else:
            csv_content = self.get_csv(columns, rows)
            if save_path:
                with open(save_path, 'w', newline='') as f:
                    f.write(csv_content)
                return 0
            else:
                return hard_cut(csv_content, max_len)
            
    def exec_sql_sf(self, sql_query, save_path, max_len, ex_id):
        with self.conns[ex_id].cursor() as cursor:
            try:
                cursor.execute(sql_query)
                column_info = cursor.description
                rows = self.get_rows(cursor, max_len)
                columns = [desc[0] for desc in column_info]
            except Exception as e:
                return "##ERROR##"+str(e)

        if not rows:
            return "No data found for the specified query.\n"
        else:
            csv_content = self.get_csv(columns, rows)
            if save_path:
                with open(save_path, 'w', newline='') as f:
                    f.write(csv_content)
                return 0
            else:
                return hard_cut(csv_content, max_len)

    def exec_sql_bq(self, sql_query, save_path, max_len):
        bigquery_credential = service_account.Credentials.from_service_account_file("./bigquery_credential.json")
        client = bigquery.Client(credentials=bigquery_credential, project=bigquery_credential.project_id)
        query_job = client.query(sql_query)
        try:
            result_iterator = query_job.result()
        except Exception as e:
            return "##ERROR##"+str(e)
        rows = []
        current_len = 0
        for row in result_iterator:
            if current_len > max_len:
                break
            current_len += len(str(dict(row)))
            rows.append(dict(row))
        df = pd.DataFrame(rows)
        # Check if the result is empty
        if df.empty:
            return "No data found for the specified query.\n"
        else:
            # Save or print the results based on the is_save flag
            if save_path:
                df.to_csv(f"{save_path}", index=False)
                return 0
            else:
                return hard_cut(df.to_csv(index=False), max_len)

    def execute_sql_api(self, sql_query, ex_id, save_path=None, api="sqlite", max_len=30000, sqlite_path=None, timeout=3):
        if api == "bigquery":
            result = self.exec_sql_bq(sql_query, save_path, max_len)
        elif api == "snowflake":
            if ex_id not in self.conns.keys():
                self.start_db_sf(ex_id)
            result = self.exec_sql_sf(sql_query, save_path, max_len, ex_id)
        elif api == "sqlite":
            # if sqlite_path not in self.conns.keys():
            #     self.start_db_sqlite(sqlite_path)
            result = self.execute_sqlite_with_timeout(sql_query, save_path, max_len, sqlite_path, timeout=timeout)
            # result = self.exec_sql_sqlite(sql_query, save_path, max_len, sqlite_path)

            # self.close_conn(sqlite_path)

        if "##ERROR##" in str(result):
            return {"status": "error", "error_msg": str(result)}
        else:
            return str(result)

    def execute_sqlite_with_timeout(self, sql_query, save_path, max_len, sqlite_path, timeout=3):
        try:
            result = func_timeout(timeout, self.exec_sql_sqlite, args=(sql_query, save_path, max_len, sqlite_path))
            return str(result)
        except FunctionTimedOut:
            print(f"##ERROR## {sql_query} Timed out")
            # append the timeout error along with the parameters to the log file
            logtxt = f"##ERROR## {sql_query} Timed out\n"
            logtxt += f"sqlite_path: {sqlite_path}\n"
            logtxt += f"save_path: {save_path}\n"
            logtxt += f"max_len: {max_len}\n"
            logtxt += f"--------\n \n"
            with open("./temp/timeouterrors.log", "a") as f:
                f.write(logtxt)
            return {"status": "error", "error_msg": f"##ERROR## {sql_query} Timed out\n"}
        except Exception as e:
            print(f"##ERROR## {sql_query} Exception: {e}")
            return {"status": "error", "error_msg": f"##ERROR## {sql_query} Exception: {e}\n"}