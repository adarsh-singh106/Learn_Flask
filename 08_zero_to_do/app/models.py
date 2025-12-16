from . import db


class User(db.Model):
    id = db.Column(db.Integer,primary_key = True)
    name = db.Column(db.String(200),nullable=False)
    # In Any Login Credentials , Username & Email --> Unique
    username= db.Column(db.String(200),unique=True,nullable=False)
    email=db.Column(db.String(200),unique=True,nullable=False)
    password=db.Column(db.String(200),nullable=False)

    # Creating a One to Many relationship
    tasks =db.relationship("Task",backref='owner',lazy=True)
    def __repr__(self):
        return f"<Username : {self.username} Email : {self.email}>"


class Task(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    task_name =db.Column(db.String(200),nullable=False)
    deadline = db.Column(db.DateTime,nullable=False)
    is_done = db.Column(db.Boolean,default=False)
    # TO contect the tasks With the user
    user_id = db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    def __repr__(self):
        return f"< Task : {self.task_name} , DeadLine : {self.deadline} , Completed? : {self.is_done}>"
