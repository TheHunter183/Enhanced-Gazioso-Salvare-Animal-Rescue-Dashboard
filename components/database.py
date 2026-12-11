import os 
from pymongo import ASCENDING, MongoClient
from dotenv import load_dotenv
from pymongo.errors import ConnectionFailure, PyMongoError

load_dotenv()

class AnimalShelter(object): 
    """ CRUD operations for Animal collection in MongoDB """ 

    def __init__(self, username=None, password=None, host=None, port=None, database=None, collection=None): 
     
        
        
        user = username or os.getenv("MONGO_USER")
        password = password or os.getenv("MONGO_PASS")
        host = host or os.getenv("MONGO_HOST", "localhost")
        port = int(port or os.getenv("MONGO_PORT", 27017))
        db_name = database or os.getenv("MONGO_DB", "aac")
        col_name = collection or os.getenv("MONGO_COL", "animals")

        # 
        # InitializesConnection 
        # 
        try:
            self.client = MongoClient(
                host=host,
                port=port,
                username=user,
                password=password
            )

            # Verifies that the connection is active
            self.client.admin.command("ping")
            self.database = self.client[db_name]
            self.collection = self.database[col_name]

            #creates compound indexes for the query optimization
            self._create_indexes()

        except ConnectionFailure as e:
            print(f"Database Connection Error: {e}")
            raise

  
    #function to create compound indexes commonly queried rescue fields    
    def _create_indexes(self):
        
        try:
            self.collection.create_index(
                [
                    ("animal_type", ASCENDING),
                    ("breed", ASCENDING),
                    ("sex_upon_outcome", ASCENDING),
                    ("age_upon_outcome_in_weeks", ASCENDING)
                ],
                name="rescue_criteria_idx"
            )
        except PyMongoError as e:
            print(f"Index Creation Error: {e}")


    def create(self, data):
        if not isinstance(data,dict) or not data:
            raise ValueError("Create failed: data must be a non-empty dictionary.")
        try:
            self.collection.insert_one(data)  # data should be dictionary
            return True
        except PyMongoError as e:
            print(f"Database Create Error: {e}")
            return False
       
            

    # method to implement the R in CRUD.
    #queries documents from the collection
    def read(self, data = None):
        if data is None: 
            data = {}
        if not isinstance(data, dict):
            raise ValueError("Read failed: data must be a dictionary.")

        try:
            return list(self.collection.find(data))
        except PyMongoError as e:
            print(f"Database Read Error: {e}")
            return []
        
        
    # method to implement the U in CRUD.
    def update(self, query, uData):
        if not isinstance(query, dict) or not query:
            raise ValueError("Update failed: query must be a non-empty dictionary.")
        if not isinstance(uData, dict) or not uData:
            raise ValueError("Update failed: update data must be a non-empty dictionary.")
        
        try:
            r = self.collection.update_many(query, {'$set' : uData}) 
            return r.modified_count
        except PyMongoError as e:
            print(f"Database Update Error: {e}")
            return 0
       
    # method to implement the D in CRUD.
    def delete(self, dData):
        if not isinstance(dData, dict) or not dData:
            raise ValueError("Delete failed: query must be a non-empty dictionary.")
        try:
            r = self.collection.delete_many(dData)  
            return r.deleted_count
        except PyMongoError as e:
            print(f"Database Delete Error: {e}")
            return 0
       