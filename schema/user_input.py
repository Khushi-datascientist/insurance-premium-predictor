from pydantic import BaseModel, Field , computed_field , field_validator
from typing import Literal, Annotated
from config.city_tier import tier_1_cities,tier_2_cities

# tier_1_cities = ["Mumbai","Delhi","Chennai","Kolkatta","Hydreabad", "Pune"]
# tier_2_cities = ["Jaipur","Chandigarh","Indore","Patna","Ranchi","Visakhapatnam","Coimbatore","Bhopal","Nagpur","Vadodra","Surat","Rajkot", "Jodhpur"," Raipur", " Amritsar", "Varanasi", "Agra", "Dehradun", "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik", "Allahabad"," Udaipur"," Aurangabad"," Hubli"," Belgaum"," Salem"," Vijayawada", "Tiruchirappalli"," Bhavnagar"," Gwalior"," Dhanbad"," Bareilly"," Aligarh"," Gaya"," Kozhikode", "Warangal", "Kolhapur", "Bilaspur", "Jalandhar", "Noida"," Guntur", "Asansol", "Siliguri"]

# creating a pyadantic model to validate the incoming data 
class UserInput(BaseModel):
    age: Annotated [int, Field(...,gt=0 ,lt=120 , description= "age of the user")]
    weight:Annotated [float ,Field(...,gt=0  , description= "weight of the user")]
    height:Annotated [float,Field(...,gt=0 ,lt=2.5 , description= "height of the user")]
    income_lpa:Annotated [float,Field(...,gt=0 , description= " Annual salary of the user in LPA")]
    smoker: Annotated [bool,Field(..., description= "Is the user a smoker")]
    city:Annotated [str,Field(..., description= "City that user belongs to:")]
    occupation: Annotated [Literal ['government_job', 'teacher','retired','business_owner', 'software_engineer','self_employed', 'doctor','private_job', 'unemployed','student'], Field(..., description="occupation of the user")]


    # creating a field validator for city  to convert in title case 
    @field_validator('city')
    @classmethod
    def normalize_city(cls, v:str)-> str:
        # as the client enters the data for city - we are removing the addional steps using strip() and title()
        v= v.strip().title()
        return v

    #now to compute the data we will use computed field  (ie ..,#calculating bmi using the  height and weight )
    @computed_field
    @property
    def bmi(self)->float:
        return self.weight/(self.height **2)


    @computed_field
    @property
    def lifestyle_risk(self)->str:
        if self.smoker and self.bmi> 30:
            return "high"
        elif self.smoker and  self.bmi >27:
            return "medium"
        else:
            return "low"

    @computed_field
    @property
    def age_group(self)->str:
        if self.age < 25:
            return "Young"
        elif self.age < 45:
            return "adult"
        elif self.age <60:
            return  "middle_age"
        return "senior"


    @computed_field
    @property
    def city_tier(self)->int:
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else:
            return 3
