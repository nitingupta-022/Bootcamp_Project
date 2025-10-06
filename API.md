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


# **Types of APIs**

1. **Route-Based APIs** : Operate on predefined routes (URLs) that represent specific actions or resources.

    - GET /api/products : Retrieve all products.
    - POST /api/products : Add a new products. 
    - GET /api/Proudcts/:id : Retrieve a product by ID.

2. **Class-Based APIs** : Use object-oriented principles, where APIs are structured around classes and methods. 

    ```python
    class ProductAPI : 
        def get(self, product_id) : 
            # Fetch product by ID
        def post(self, data) : 
            # Add new product
    ```

