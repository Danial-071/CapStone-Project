from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from pydantic import BaseModel, Field, ValidationError
from typing import List, Optional
import json
import os
import shutil
import io
import unittest
from unittest.mock import patch
import re

FILEPATH = 'structured_restaurant_data.json'
BACKUP_PATH = 'structured_restaurant_data.json.bak'
EXAMPLE_RESTAURANT_PARAGRAPH = 'Down in **Santa Monica**, **Mar de Cortez** serves as a **sun-drenched**, **casual taqueria** specializing in **Baja-style seafood**. With a **4.2/5** rating, it captures the salt-air energy of the coast through its signature beer-battered snapper tacos and zesty octopus ceviche, making it a premier spot for open-air dining near the pier. Price range: 

## Exercise 1: Integrate the LLM model from Lesson 1

You will need the LLMs you defined in lesson 1 to structure new restaurant paragraph inputs. In addition to these functions, you will need to implement a new function `new_data_entry_process(paragraph, itemId)`, which takes inputs:

-   `paragraph`: the new restaurant paragraph;
    
-   `itemId`: the ID of this new item.
    

This new function combines and uses the generative models you defined in lesson 1 to structure a given new restaurant paragraph.

In your `restaurant_data_management.py`, copy and paste the following code block and complete the functions.

  **Important**: Take a screenshot of your implementation of the `new_data_entry_process()` and name it `M1L3_new_data_entry_process.jpg`.

# Validation
from pydantic import BaseModel, Field, ValidationError
from typing import List, Optional

### 3.1. Define the schema
class Restaurant(BaseModel):
    name: str
    location: str
    type: str
    food_style: str
    rating: Optional[float] = None
    price_range: Optional[int] = None
    signatures: List[str] = Field(default_factory=list)
    vibe: Optional[str] = None
    environment: str
    shortcomings: List[str] = Field(default_factory=list)


### 3.2. Use the validation method to validate the test_response from the unit test

```python
#Update your restaurant_data_structure_prompt_generation
def restaurant_data_structure_prompt_generation(restaurant_paragraph,output):
	system_msg = "You are an expert at pasring any given messy data into a JSON format"
    usr_msg = f"Review the following messy data {restaurant_paragraph} and extract values from it in JSON format :{output} "
    
    return system_msg, usr_msg

# Might need to explain why we are using granite here (cheap)
def llm_model(system_msg, prompt_txt, params=None):
	credentials = Credentials(
    url="https://us-south.ml.cloud.ibm.com"
    )
    project_id = "skills-network"

    # 2. Define generation parameters
    parameters = {
        GenParams.DECODING_METHOD: DecodingMethods.GREEDY,
        GenParams.MAX_NEW_TOKENS: 512,
        GenParams.TEMPERATURE: 0.2,
    }

    # 3. Initialize Llama 4 Maverick multimodal model
    model = ModelInference(
        model_id="meta-llama/llama-4-maverick-17b-128e-instruct-fp8",
        params=parameters,
        credentials=credentials,
        project_id=project_id,
    )

    messages = [("system",system_msg),("human",prompt_txt)]
    response = model.chat(messages = messages)

def JSON_auto_repair_prompts(response, error_message):
	system_msg = "You are an expert text parser. Revrew the user's given response object and the error message and fix it"
    usr_msg = f"Inspect this JSON : {response} and the error message : {error_message} and fix the response object so that error is fixed"
    return system_msg,usr_msg

def new_data_entry_process(paragraph, itemId):
	system, usr = restaurant_data_structure_prompt_generation(paragraph)
    try :
        response = llm_model(system_msg,usr_msg)
        response["itemId"] = itemId
        restaurant_data = Restaurant.model_validate_json(test_response)
        print(f"Success! Validated: {restaurant_data.name}")

    except ValidationError as e:
        print(f"Validation failed: {e.json()}")
        system,usr = JSON_auto_repair_prompts(response,error_message)
        restaurant_data = llm_model(system, usr)
        restaurant_data["ItemId"] = itemId

    with open(FILEPATH, 'r+') as f:
        f.write(response)
        f.flush()
    

def manage_restaurants(file_path, backup_path):
    while True:
        data = load_data(file_path)
        print(f"\n🏨 RESTAURANT DATABASE | Records: {len(data)}")
        print("1. Browse All (Names)")
        print("2. View Detailed Record")
        print("3. Add New Restaurant")
        print("4. Edit Restaurant Info")
        print("5. Delete Restaurant")
        print("6. Exit")
        
        choice = input("\nAction: ")

        if choice == '1':
            print("\n--- Current Listings ---")
		
            with open(FILEPATH, 'r') as f:
                data = f.read()
            data_list = re.strip("\n", data)   
            data_list = [l for l in data_list if l != " "]
            for i in data_list:
                print(i['name'])
        
        elif choice == '2':
			
            index = input("ENter the record number you want to see : ")
            if(index > len(data_list)-1 or index < 0 )
                print("Invalid index") 
                break 
            else 
                print(data_list[index])    

        elif choice in ['3', '4', '5']:
            # Strict Security Warning
            print("\n❗ SECURITY WARNING: You are entering write-mode.")
            print("Changes will be saved to the database immediately.")
            confirm = input("Are you sure? (type 'yes' to proceed): ").lower()
            if confirm != 'yes':
                print("Operation cancelled.")
                continue

            if choice == '3': # ADD NEW DATA
				itemId = 1000000 + len(data) + 1 #the item id for the new data
				des = input("Enter the new restaurant's description :")
                new_data_entry_process(des,itemId)

                print("✅ Restaurant added.")

            elif choice == '4': # EDIT DATA
				
                idx = input("Enter the record index : ")
                if (idx > len(data_list)-1 or index < 0)
                    print("Invalid index")
                else
                    for i,_ in data_list[idx].items():
                        val = input(F"Enter a new value for {i} :")
                        if val:
                            data_list[idx][i] = val
                    f = open(FILEPATH, 'w') 
                    f.write(data_list)
                    f.flush()     
                    print("Record updated")  


            elif choice == '5': # DELETE DATA
				
                idx = input("Enter the record index : ")
                  if (idx > len(data_list)-1 or index < 0)
                    print("invalid index")
                  else
                    data_list.pop(idx)
                    f = open(FILEPATH, 'w')
                    f.write(data_list)
                    f.flush()
                    print("Deleted successfully")

        elif choice == '6': # EXIT
            break
        else:
            print("Invalid input.")

# RUN THE UI
if __name__ == "__main__":
    manage_restaurants()

class TestRestaurantDatabase(unittest.TestCase):
    
    def setUp(self):
        """Create a temporary clean database for testing."""
        self.test_file = 'structured_restaurant_data_unit_test.json'
        self.test_file_backup = 'structured_restaurant_data_unit_test.json.bak'
        self.initial_data = [{"name": "Test Cafe", "location": "Test City"}]
        with open(self.test_file, 'w') as f:
            json.dump(self.initial_data, f)

    def tearDown(self):
        """Clean up the test file after tests."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
		if os.path.exists(self.test_file_backup):
			os.remove(self.test_file_backup)

    @patch('builtins.input')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_add_and_delete_restaurant_success(self, mock_stdout, mock_input):
        """
        Test Scenario: Add a new restaurant.
        Inputs: '3' (Add), 'yes' (Confirm), 'New Burger Joint', '6' (Exit)
        """
        # We mock the sequence of user inputs
        mock_restaurant = 'The Copper Sprout is a high-concept, Modern Appalachian farm-to-table destination that blends an industrial-chic aesthetic with rustic forest charm, featuring reclaimed wood and amber lighting to create a sophisticated yet cozy vibe. Priced in the $$ category, the menu celebrates seasonal foraging and local heritage, headlined by signature dishes like Cast-Iron Smoked Trout with pickled fiddlehead ferns and hand-foraged Wild Mushroom Risotto with aged goat cheese. The experience is designed to be intimate and earthy, making it a premier spot for those seeking high-quality, smokehouse-influenced cuisine in a refined, atmospheric setting.'
        mock_input.side_effect = ['3', 'yes', mock_restaurant, '6']
        
        # Run the app
        try:
            manage_restaurants(self.test_file, self.test_file_backup)
        except SystemExit:
            pass # Handle exit if your script uses sys.exit()

        # Check if the data was actually saved
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        print(data)
        self.assertEqual(len(data), 2)
        self.assertIn("✅ Restaurant added.", mock_stdout.getvalue())

        mock_input.side_effect = ['5', 'yes', 1, '6']
        
        # Run the app
        try:
            manage_restaurants(self.test_file, self.test_file_backup)
        except SystemExit:
            pass # Handle exit if your script uses sys.exit()

        # Check if the data was actually saved
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        print(data)
        self.assertEqual(len(data), 1)

    @patch('builtins.input')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_delete_security_cancel(self, mock_stdout, mock_input):
        """
        Test Scenario: Try to delete but say 'no' to security warning.
        Inputs: '5' (Delete), 'no' (Cancel), '6' (Exit)
        """
        mock_input.side_effect = ['5', 'no', '6']
        
        manage_restaurants(self.test_file, self.test_file_backup)
        
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        self.assertEqual(len(data), 1) # Data should remain unchanged
        self.assertIn("Operation cancelled.", mock_stdout.getvalue())
		
if __name__ == "__main__":
    unittest.main() # Unit Test
	# manage_restaurants(FILEPATH, BACKUP_PATH) # Actual UI Call
