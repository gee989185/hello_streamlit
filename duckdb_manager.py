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
            SELECT c.custid, c.name, b.bookname, o.orderdate, o.saleprice
            FROM Customer c
            LEFT JOIN Orders o ON c.custid = o.custid
            LEFT JOIN Book b ON o.bookid = b.bookid
            WHERE c.name = ?
            """
    result = conn.execute(sql_lookup, (name,)).df()
    tab1.write(result)

    if not result.empty:
        custid = result['custid'].iloc[0]
        tab2.write("고객번호: " + str(custid))
        tab2.write("고객명: " + name)
        select_book = tab2.selectbox("구매 서적:",books)

    else: # 새로 회원 등록

        if tab1.button(f"'{name}' 님을 신규 고객으로 등록"):
            # 1. 새로운 custid 계산
            max_id_result = query("SELECT MAX(custid) FROM Customer")[0][0]
            new_custid = (max_id_result if max_id_result is not None else 0) + 1

            # 2. 고객 테이블에 INSERT (주소, 전화는 '미상'으로 처리)
            sql_insert_cust = "INSERT INTO Customer (custid, name, address, phone) VALUES (?, ?, '미상', '미상');"
            conn.execute(sql_insert_cust, (new_custid, name))

            tab1.success(f"새 고객 '{name}' 님이 등록되었습니다.")
            st.rerun()  # 강제 재실행하여 다음 단계를 준비



        if select_book is not None and select_book != "None":
            bookid = select_book.split(",")[0]
            dt = time.strftime('%Y-%m-%d', time.localtime())
            # max(orderid) 가져오기
            max_id_result = query("SELECT MAX(orderid) FROM Orders")[0][0]
            orderid = (max_id_result if max_id_result is not None else 0) + 1
            price = tab2.text_input("금액")

            if len(price) > 0:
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