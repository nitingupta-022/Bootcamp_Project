from flask import Flask, request



# Set up basic application in Flask
app = Flask(__name__) 



# Route-Based API
@app.route("/api/", methods = ["GET", "POST"])
def home() : 
    return {"message" : "This is a route-based API"}, 200


# Class-Based API
class Home() : 
    def get(self) : 
        return {"message" : "This is a class-based API"}, 200
    
    def post(self) : 
        return {"message" : "This is a class-based-post API"}, 200

house_api = Home()

@app.route("/api/class", methods = ["GET", "POST"])
def home_api() : 
    if request.method == "POST" : 
        return house_api.post()
    return house_api.get()



if __name__ == "__main__" : 
    app.run(debug = True)




'''
Technologies Used : 
flask
flask_restful
redis
celery
flask_cors
flask_caching
flask_jwt_extended
flask_sqlalchemy
'''