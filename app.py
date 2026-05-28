from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_restx import Api, Resource, fields
import os

# =========================================
# FLASK CONFIG
# =========================================

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'sqlite:///db.sqlite'
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================================
# SWAGGER / RESTX CONFIG
# =========================================

api = Api(
    app,
    version='1.0',
    title='Todo API',
    description='REST API for Todo Management',
    doc='/swagger'
)

ns = api.namespace('api/todos', description='Todo operations')

# =========================================
# DATABASE MODEL
# =========================================

class Todo(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    task = db.Column(
        db.String(1000),
        nullable=False
    )

    complete = db.Column(
        db.Boolean,
        default=False
    )

    user_id = db.Column(db.Integer)

    def to_dict(self):

        return {
            'id': self.id,
            'task': self.task,
            'complete': self.complete,
            'user_id': self.user_id
        }

# =========================================
# SWAGGER MODEL
# =========================================

todo_model = api.model('Todo', {
    'id': fields.Integer(readOnly=True),
    'task': fields.String(required=True),
    'complete': fields.Boolean,
    'user_id': fields.Integer
})

# =========================================
# WEB ROUTES
# =========================================

@app.route('/')
def index():

    todoList = Todo.query.all()

    return render_template(
        'base.html',
        todo_list=todoList
    )

# ADD TASK
@app.route('/add', methods=['POST'])
def add():

    title = request.form.get('title')

    if not title:
        return redirect(url_for('index'))

    newTask = Todo(
        task=title,
        complete=False
    )

    try:

        db.session.add(newTask)
        db.session.commit()

        return redirect(url_for('index'))

    except Exception as e:

        return str(e)

# DELETE TASK
@app.route('/delete/<int:todo_id>')
def delete(todo_id):

    task = db.session.get(Todo, todo_id)

    if not task:
        return "Task not found"

    try:

        db.session.delete(task)
        db.session.commit()

        return redirect(url_for('index'))

    except Exception as e:

        return str(e)

# UPDATE TASK
@app.route('/update/<int:todo_id>')
def update(todo_id):

    task = db.session.get(Todo, todo_id)

    if not task:
        return "Task not found"

    task.complete = not task.complete

    try:

        db.session.commit()

        return redirect(url_for('index'))

    except Exception as e:

        return str(e)

# =========================================
# REST API ROUTES FOR TESTING
# =========================================

@app.route('/api/todos', methods=['GET'])
def api_get_todos():

    todos = Todo.query.all()

    return jsonify(
        [todo.to_dict() for todo in todos]
    ), 200


@app.route('/api/todos', methods=['POST'])
def api_create_todo():

    data = request.get_json()

    if not data or 'task' not in data:

        return jsonify({
            'error': 'Task field is required'
        }), 400

    new_todo = Todo(
        task=data['task'],
        complete=False,
        user_id=data.get('user_id', 1)
    )

    db.session.add(new_todo)
    db.session.commit()

    return jsonify(
        new_todo.to_dict()
    ), 201


@app.route('/api/todos/<int:id>', methods=['PUT'])
def api_update_todo(id):

    todo = db.session.get(Todo, id)

    if not todo:

        return jsonify({
            'error': 'Todo not found'
        }), 404

    data = request.get_json()

    if 'task' in data:
        todo.task = data['task']

    if 'complete' in data:
        todo.complete = data['complete']

    db.session.commit()

    return jsonify(
        todo.to_dict()
    ), 200


@app.route('/api/todos/<int:id>', methods=['DELETE'])
def api_delete_todo(id):

    todo = db.session.get(Todo, id)

    if not todo:

        return jsonify({
            'error': 'Todo not found'
        }), 404

    db.session.delete(todo)
    db.session.commit()

    return jsonify({
        'message': 'Todo deleted successfully'
    }), 200

# =========================================
# SWAGGER RESOURCE CLASSES
# =========================================

@ns.route('')
class TodoList(Resource):

    @ns.marshal_list_with(todo_model)
    def get(self):

        todos = Todo.query.all()

        return [todo.to_dict() for todo in todos]

    @ns.expect(todo_model)
    @ns.marshal_with(todo_model, code=201)
    def post(self):

        data = request.get_json()

        if not data or 'task' not in data:

            api.abort(
                400,
                'Task field is required'
            )

        new_todo = Todo(
            task=data['task'],
            complete=False,
            user_id=data.get('user_id', 1)
        )

        db.session.add(new_todo)
        db.session.commit()

        return new_todo.to_dict(), 201


@ns.route('/<int:id>')
class TodoResource(Resource):

    @ns.expect(todo_model)
    @ns.marshal_with(todo_model)
    def put(self, id):

        todo = db.session.get(Todo, id)

        if not todo:

            api.abort(
                404,
                'Todo not found'
            )

        data = request.get_json()

        if 'task' in data:
            todo.task = data['task']

        if 'complete' in data:
            todo.complete = data['complete']

        db.session.commit()

        return todo.to_dict(), 200

    def delete(self, id):

        todo = db.session.get(Todo, id)

        if not todo:

            api.abort(
                404,
                'Todo not found'
            )

        db.session.delete(todo)
        db.session.commit()

        return {
            'message': 'Todo deleted successfully'
        }, 200

# =========================================
# MAIN
# =========================================

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    port = int(
        os.environ.get('PORT', 5000)
    )

    app.run(
        host='0.0.0.0',
        port=port,
        debug=True
    )
















