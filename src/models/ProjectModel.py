from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from models import DataBaseEnum

class ProjectModel(BaseDataModel):
    def __init__(self, db_client:object):
        super().__init__(db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

    # This solves the problem of you needing to call the indexing as you are calling the init because you can't call an async from the init method
    # This function does both calls the init and also calls the async function
    @classmethod
    async def create_instance(cls, db_client:object):
        instance = cls(db_client) # This calls the init method
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_PROJECT_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]
            indexes = Project.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"], # Field and order
                    name = index["name"],
                    unique = index["unique"]
                )

    async def create_project(self, project: Project): # Add project to the database and return its id
        result = await self.collection.insert_one(project.model_dump(by_alias=True, exclude_unset=True))
        project.id = result.inserted_id
        return project

    async def get_project_or_create_one(self, project_id: str):
        record = await self.collection.find_one({
            "project_id": project_id,
        })
 
        if record is None:
            # create new project
            project = Project(project_id=project_id)
            project = await self.create_project(project=project)
            return project

        return Project(**record) # This is used to change the record from a dictionary back to a project datatype

    async def get_all_projects(self, page: int = 1, page_size: int = 10):
        # count the total number of documents
        total_documents = await self.collection.count_documents({}) # Because I want it to count everything inside the database the filter ({}) is empty

        # Calculate the number of pages
        total_pages = total_documents // page_size
        if total_documents % page_size > 0:
            total_pages += 1

        cursor = self.collection.find().skip((page-1) * page_size).limit(page_size)
        projects = []
        async for document in cursor:
            projects.append(
                Project(**document)
            )
        return projects, total_pages
