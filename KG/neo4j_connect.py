# -*- coding: utf-8 -*-
from neo4j import GraphDatabase

class Neo4jConnection:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        self.driver.close()
    
    def run_query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(query, parameters)
            return [record.data() for record in result]

# 示例用法
if __name__ == "__main__":
    # 替换为你的Neo4j数据库连接信息
    uri = "bolt://localhost:7687"
    user = "neo4j"
    password = "685464mjh"
    
    try:
        # 创建连接
        connection = Neo4jConnection(uri, user, password)
        print("Successfully connected to Neo4j database")
        
        # 执行示例查询
        query = "MATCH (n) RETURN n LIMIT 5"
        results = connection.run_query(query)
        print("Query results:")
        for record in results:
            print(record)
        
    except Exception as e:
        print(f"Connection failed: {e}")
    finally:
        # 关闭连接
        if 'connection' in locals():
            connection.close()
            print("Connection closed")