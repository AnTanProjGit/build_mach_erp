import psycopg2

conn = psycopg2.connect(host='localhost', port=5432, dbname='buildingmachinedb', user='postgres', password='postgres')
conn.autocommit = True
cur = conn.cursor()

schemas = ['branch', 'customer', 'fleet', 'maintenance', 'driver', 'subrent', 'crm', 'erp', 'forms', 'audit', 'rag', 'meta']
for s in schemas:
    cur.execute(f"DROP SCHEMA IF EXISTS {s} CASCADE")
    print(f'Dropped: {s}')

cur.close()
conn.close()
print('All schemas dropped!')
