from flask import Flask, request, jsonify
from azure.cosmos import CosmosClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime

load_dotenv()

app = Flask(__name__)



from azure.cosmos import CosmosClient
import os
from dotenv import load_dotenv

load_dotenv()

COSMOS_CONNECTION_STRING = os.getenv("COSMOS_CONNECTION_STRING")

print("DEBUG:", COSMOS_CONNECTION_STRING)  # keep this temporarily

client = CosmosClient.from_connection_string(COSMOS_CONNECTION_STRING)

# client = CosmosClient(
#     "https://cosmos-apeksha-demo.documents.azure.com:443/",
#     credential="https://cosmos-apeksha-demo.documents.azure.com:443/"
# )
database = client.get_database_client("blogdb")
container = database.get_container_client("posts")


# GET all posts
@app.route('/posts', methods=['GET'])
def get_posts():
    items = list(container.read_all_items())
    return jsonify(items)


# GET single post
@app.route('/posts/<id>', methods=['GET'])
def get_post(id):
    query = f"SELECT * FROM c WHERE c.id = '{id}'"
    items = list(container.query_items(query, enable_cross_partition_query=True))

    if not items:
        return jsonify({"error": "Post not found"}), 404

    return jsonify(items[0])


# CREATE post
@app.route('/posts', methods=['POST'])
def create_post():
    data = request.json

    if not all(k in data for k in ("title", "content", "author")):
        return jsonify({"error": "Missing fields"}), 400

    post = {
        "id": str(uuid.uuid4()),
        "title": data["title"],
        "content": data["content"],
        "author": data["author"],
        "timestamp": datetime.utcnow().isoformat()
    }

    container.create_item(body=post)
    return jsonify(post), 201


# DELETE post
@app.route('/posts/<id>', methods=['DELETE'])
def delete_post(id):
    query = f"SELECT * FROM c WHERE c.id = '{id}'"
    items = list(container.query_items(query, enable_cross_partition_query=True))

    if not items:
        return jsonify({"error": "Post not found"}), 404

    post = items[0]
    container.delete_item(item=post, partition_key=post["author"])

    return jsonify({"message": "Deleted successfully"})

if __name__ == '__main__':
    app.run(debug=True)