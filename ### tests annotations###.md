### tests annotations###
05/12/2026
create user test;;;
curl -X 'POST' \
  'http://127.0.0.1:8000/users/create' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "not_a_user": "string",
  "power": "USER",
  "password123": "string"
}'---> have a problem with the validation, it is very strict
the validation:
------> 
class UserCreate(UserBase):
    password: str

    @model_validator(mode="after")
    def check_password(self):
        if not self.password or not self.password.strip():
            criticalCampEmply()
        return self
