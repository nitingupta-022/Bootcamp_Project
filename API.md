# **API (Application Programming Interface)**

## What is an API ?

An API (Application Programming Interface) is a set of rules and protocols that allows one application to communicate with another. It serves as an intermediary, enabling software systems to interact and exchange data. 

For example, when you use a weather app, the app communicate with a weather service's API to fetch the latest weather update. 

## Why do we need API ? 

APIs are essential because they : 

- **Enable Communication** : Allow different software systems to talk to each other (ex : a mobile app and a server).

- **Encourage Modularity** : Promote the separation of concerns by dividing systems into independent components.

- **Increase Efficiency** : Automate tasks by allowing systems to retrieve or send data without manual intervention.

- **Facilitate Intervention** : Connect third part services  (ex : payment gateways, social media logins). 

- **Provide Consistency** : Enforce stardized communication between different applications.


# **What is a RESTful API ?**

A RESTful API is an API that follows the principles of REST (Representational State Transfer), an architectural style for designing networked applications. RESTful APIs use HTTP methods and are stateless. 

Key features/Constraints of a RESTful API : 

- **Stateless** : Each request from the client contains all the necessary information. 

- **Resource-Based** : Operates on resources (ex : users, products) identified by URLs. 

- **HTTP Methods** : 
    - GET : Retrieve data (ex : fetch user details). 
    - POST : Create new data (ex : add a new user). 
    - Pull/PATCH : Update existing data (ex : edit user details). 
    - DELETE : Remove data (ex : delete a user). 

- **JSON/XML** : Data is typically sent and received in JSON or XML formats.


# **Types of APIs From Syntx POV**

1. **Route-Based APIs** : Operate on predefined routes (URLs) that represent specific actions or resources.

    - GET /api/products : Retrieve all products.
    - POST /api/products : Add a new products. 
    - GET /api/Proudcts/:id : Retrieve a product by ID.

    ```python
    '''Route-Based API'''

    '''taking input in json format'''
    # Create a doctor 
    @app.route('/admin/create_doctor', methods = ["POST"]) 
    def create_doctor() : 
        if request.method == "POST" : 
            data = request.get_json() 
            name = data.get("name")
            department = data.get("department")
            experience = data.get("experience")
            doctor = Doctor(name = name, department = department, exper = erperience)
            db.session.add(doctor)
            db.session.commit()
            return {"message" : "Doctor created successfully!!"}, 200

    # Update doctor details 
    @app.route('/admin/edit_doctor/<int:doctor_id>', methods = ["PUT"])
    def edit_doctor(doctor_id) : 
        doctor = Doctor.query.get_or_404(doctor_id)

        data = request.get_json() 
        doctor.name = data.get("name")
        doctor.department = data.get("department")
        doctor.experience = data.get("experience")
        db.session.commit()
        return {"message" : "Doctor details updated successfully!!"}, 200

    # Delete a doctor 
    @app.route('/admin/delete_doctor/<int:doctor_id>', methods = ["DELETE"]) 
    def delete_doctor(doctor_id) : 
        doctor = Doctor.query.get_or_404(doctor_id) 

        db.session.delete(doctor) 
        db.commit()
        return {"message" : "Doctor deleted successfully!!"}, 200


    '''Giving response in json format'''
    # Get doctor details 
    @app.route('admin/create_doctor', methods = ["GET"] ) # this is equivalent to @app.route('/admin/create_doctor', methods = ["POST"]) 
    def doctor() : 
        doctors = Doctor.query.all()
        doctor_json = [ ] 
        for doctor in doctors : 
            doctor_dict = {"name" : doctor.name, "department" : doctor.department, "experience" : doctor.experience}
            doctor_json.append(doctor_dict)
        return doctor_json, 200

    ```

2. **Class-Based APIs** : Use object-oriented principles, where APIs are structured around classes and methods. 

    ```python
    from flask import request
    from flask_restful import Resource, Api

    api = Api()

    '''Class-Based API'''
    class DoctorApi(Resource) : 
            def get(self) : 
                doctors = Doctor.query.all() 
                doctor_json = [ ]
                for doctor in doctors : 
                    doctor_dict = {"name" : doctor.name, "department" : doctor.department, "experience" : doctor.experience} 
                    doctor_json.append(doctor_dict)
                return doctor_json, 200

            def post(self) : 
                data = request.get_json()
                name = data.get("name")
                department = data.get("department")
                experience = data.get("experience")
                doctor = Doctor(name = name, department = department, experience = experience)
                db.session.add(doctor)
                db.session.commit() 
                return {"message" : "Doctor Created"}, 200
            
            def put(self, doctor_id) : 
                doctor = Doctor.query.get_or_404(doctor_id) 
                data = request.get_json() 
                doctor.name = data.get("name") 
                doctor.department = data.get("department")
                doctor.experience = data.get("experience")
                db.session.commit() 
                return {"message" : "Doctor details Updated"}, 200
            
            def delete(self, doctor_id) : 
                doctor = Doctor.query.get_or_404(doctor_id)
                db.session.delete(doctor)
                db.session.commit() 
                return {"message" : "Doctor Deleted"}, 200


    api.add_resource(DoctorApi, '/api/admin/', '/api/admin/<int:doctor_id>')
    ```

