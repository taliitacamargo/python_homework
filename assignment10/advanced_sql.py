import sqlite3 

conn = None


try:
    with sqlite3.connect("../db/lesson.db") as conn:
        conn.execute("PRAGMA foreign_keys = 1")
        cursor = conn.cursor()
        print("Connected to lesson.db")
        
        # Task 1
        cursor.execute("""SELECT o.order_id, SUM(p.price * li.quantity)
        AS total_price FROM orders o JOIN line_items li ON o.order_id = li.order_id 
        JOIN products p ON li.product_id = p.product_id 
        GROUP BY o.order_id ORDER BY o.order_id 
        LIMIT 5;"""
        )

        for row in cursor.fetchall():
            print("Task 1: ", row)

        #Task 2
        cursor.execute("""SELECT c.customer_name, AVG(sub.total_price) AS average_total_price
        FROM customers c
        LEFT JOIN (
           SELECT o.customer_id AS customer_id_b, SUM(p.price * li.quantity) AS total_price
                FROM orders o JOIN line_items li ON o.order_id = li.order_id 
                JOIN products p ON li.product_id = p.product_id 
                GROUP BY o.order_id
        ) AS sub
        ON c.customer_id = sub.customer_id_b
        GROUP BY c.customer_id;"""
        )

        for row in cursor.fetchall():
            print("Task 2: ", row)

        # Task 3
        cursor.execute("""
            SELECT c.customer_id
            FROM customers c
            WHERE c.customer_name = 'Perez and Sons'
        """)
        customer_id = cursor.fetchone()[0]

        cursor.execute("""
            SELECT e.employee_id
            FROM employees e
            WHERE e.first_name = 'Miranda' AND e.last_name = 'Harris'
        """)
        employee_id = cursor.fetchone()[0]

        cursor.execute("""
            SELECT p.product_id
            FROM products p
            ORDER BY p.price
            LIMIT 5
        """)
        product_ids = cursor.fetchall()

        try:
            cursor.execute("""
                INSERT INTO orders (customer_id, employee_id, date)
                VALUES (?, ?, date('now'))
                RETURNING order_id
            """, (customer_id, employee_id))
            order_id = cursor.fetchone()[0]

            quantity = 10
            for (product_id,) in product_ids:
                cursor.execute("""
                    INSERT INTO line_items (order_id, product_id, quantity)
                    VALUES (?, ?, ?)
                """, (order_id, product_id, quantity))

            conn.commit()

        except sqlite3.Error as e:
            conn.rollback()
            print("Transaction failed: ", e)

        else:
            # Only runs if the transaction committed, so order_id is set
            cursor.execute("""
                SELECT li.line_item_id, li.quantity, p.product_name
                FROM line_items li
                JOIN products p ON li.product_id = p.product_id
                WHERE li.order_id = ?
            """, (order_id,))
            for row in cursor.fetchall():
                print("Task 3: ", row)

        # Task 4
        cursor.execute("""
            SELECT e.employee_id, e.first_name, e.last_name,
                   COUNT(o.order_id) AS order_count
            FROM employees e
            JOIN orders o ON e.employee_id = o.employee_id
            GROUP BY e.employee_id
            HAVING COUNT(o.order_id) > 5
        """)
        for row in cursor.fetchall():
            print("Task 4: ", row)


        # Task 4:
        

except sqlite3.Error as e:
    print(f"A database error occurred: {e}")



if conn is not None:
    conn.close()