from flask import Flask, request, jsonify, abort

app = Flask(__name__)

# In-memory store: {id: {id, title, done}}
todos = {}
next_id = 1


def _todo_or_404(todo_id):
    todo = todos.get(todo_id)
    if todo is None:
        abort(404, description=f"Todo {todo_id} not found")
    return todo


@app.route("/todos", methods=["GET"])
def list_todos():
    return jsonify(list(todos.values()))


@app.route("/todos", methods=["POST"])
def create_todo():
    global next_id
    body = request.get_json(silent=True) or {}
    title = body.get("title", "").strip()
    if not title:
        abort(400, description="'title' is required")
    todo = {"id": next_id, "title": title, "done": False}
    todos[next_id] = todo
    next_id += 1
    return jsonify(todo), 201


@app.route("/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id):
    return jsonify(_todo_or_404(todo_id))


@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    todo = _todo_or_404(todo_id)
    body = request.get_json(silent=True) or {}
    if "title" in body:
        title = body["title"].strip()
        if not title:
            abort(400, description="'title' cannot be empty")
        todo["title"] = title
    if "done" in body:
        if not isinstance(body["done"], bool):
            abort(400, description="'done' must be a boolean")
        todo["done"] = body["done"]
    return jsonify(todo)


@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    _todo_or_404(todo_id)
    del todos[todo_id]
    return "", 204


@app.errorhandler(400)
@app.errorhandler(404)
def error_handler(e):
    return jsonify({"error": str(e.description)}), e.code


if __name__ == "__main__":
    app.run(debug=True)
