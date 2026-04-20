from database import ClientDatabase
db = ClientDatabase()
clients = db.get_all_clients()
print(f"Found {len(clients)} clients")
for client in clients:
    print(f"  - {client['_id']}: {client['first_name']} {client['last_name']}")
    db.delete_client(client['_id'])
    print(f"    Deleted")
print("Database cleaned")
