import streamlit as st
import duckdb
import pandas as pd
import time

conn = duckdb.connect(database= 'madang.db', read_only= False)
cursor = conn.cursor()

st.title("마당 서점 관리 시스템(ver.DuckDB)")

def query(sql):
    return conn.execute(sql).fetchall()

def query_df(sql):
    return conn.execute(sql).df()

books= [None]
# 모든 책 '.'로 구분해서 가져오기
result = query("SELECT bookid, bookname FROM Book")
for res in result:
    books.append(f"{res[0]},{res[1]}")

tab1, tab2= st.tabs(["고객 조회", "거래 입력"])
name= ""
custid= 999
result= pd.DataFrame()
name= tab1.text_input("고객명")
select_book= ""

if len(name) > 0:
    sql_lookup = f"""
            SELECT custid, name, bookname, orderdate, saleprice
            FROM Orders INNER JOIN Book USING (bookid)
            INNER JOIN Customer USING (custid)
            WHERE name = ?
            """
    result = conn.execute(sql_lookup, (name,)).df()
    tab1.write(result)

    if not result.empty:
        custid = result['custid'].iloc[0]
        tab2.write("고객번호: " + str(custid))
        tab2.write("고객명: " + name)
        select_book = tab2.selectbox("구매 서적:",books)

        if select_book is not None and select_book != "None":
            bookid = select_book.split(",")[0]
            dt = time.strftime('%Y-%m-%d', time.localtime())
            # max(orderid) 가져오기
            max_id_result = query("SELECT MAX(orderid) FROM Orders")[0][0]
            orderid = (max_id_result if max_id_result is not None else 0) + 1
            price = tab2.text_input("금액")

            sql_insert = f"""
                    INSERT INTO Orders (orderid, custid, bookid, saleprice, orderdate) 
                    VALUES (?,?,?,?,?);
                    """
            values = (orderid, custid, bookid, int(price), dt)

            if tab2.button('거래 입력'):
                cursor.execute(sql_insert, values)
                tab2.write('거래가 입력되었습니다.')
                st.rerun()

conn.close()