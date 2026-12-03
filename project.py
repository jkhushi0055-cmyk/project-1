import json
import random
import string
class bank:
    database="data.json"
    data=[]
    try:
        with open("data.json","r") as fs:
            data=json.loads(fs.read())
    except Exception as err:
        print(f"an err occured as{err}")        
    @classmethod
    def __update(cls):
        with open("data.json","w")as fs:
            fs.write(json.dumps(bank.data))
    def __generate_account():
        digit=random.choices(string.digit,k=3)
        alpha=random.choices(string.ascii_latter,k=2)
        special=random.choices("!@#$%^&*()",k=2)
        id=digit+alpha+special
        random.shuffle(id)
        return "".join(id)        
    def createaccount(self):
        info={
            "name":input("enter your name"),
            "age":int(input("enter your age")),
            "contact":int(input("enter your contact")),
            "email":input("enter your email id"),
            "pin":int(input("enter your pin")),
            "accountNO":bank.__generate_account(),
            "balance":0
        }

        if info["age"]<18 or len(str(info["pin"])) !=4:
            print("you are unable for creating account")

        else:
            print("bank account created successfully")
            for key,value in info.items():
                print(f"{key}:{value}") 
            bank.data.append(info) 
            bank.__update() 
    def deositemoney(self):
        accountNO=input("enter your account number:")
        pin=int(input("enter your 4 digit pin"))
        user_data=[]
        for i in bank.data:
            if i["accountNO."]==accountNO and i["pin"]==pin:
                user_data.append(i)
        if user_data==False:
            print("no such user exists")
        else:
            amount=int(input("enter your deposite amount"))
            if amount>10000 or amount<0:
                print("sorry too big amount")
            else:
                user[0]["balance"]+=amount
                bank.__update()
                print("money deposited successfully")


    def withdrowmoney(self):
        accountNO=input("enter your account number:")
        pin=int(input("enter your 4 digit pin"))
        user=[]
        for i in bank.data:
            if i["accountNO."]==accountNO and i["pin"]==pin:
                user.append(i)
            if user==False:
                print("no such user exists")
            else:
                amount=int(input("enter your withdrow amount"))
                if amount>10000 or amount<0:
                    print("sorry too big amount")
                else:
                    user[0]["balance"]-=amount
                    bank.__update()
                    print("money withdrow successfully") 
    def showdetails(self):
        accountno=int(input("enter your account no:"))
        pin=int(input("enter your pin:"))
        user=[]
        for i in bank.data:
            if i["accountNO"]==accountno and i["pin"]==pin:
                user.append(i)
        for key,value in user[0].items():
            print(f"{key}:{value}")

    
    def deleteuser(self):
        
        accountNo=input("enter your account number:")
        pin=int(input("enter your pin:"))
        user=[]
        for i in bank.data:
            if i["accountNO"]==accountNo and i["pin"]==pin:
                user.append(i)
            if user==False:
                print("no such user exists")
            else:
                cheak=input("do u really want to delete your account(y/n):")
                if cheak=="y" or cheak=="n":
                    print("bypassed")
                else:
                    bank.data.remove(user[0])
                    bank.__update()
    def updatedetails(self):
        account=input("enter your account number:")
        pin=int(input("enter your pin:"))
        user=[]
        for i in bank.data:
            if i["accountNO"]==account and i["pin"]==pin:
                user.append(i)
        if user==False:
            print("no such user exists")
        else:
            print("you can not update account number and your balance")
            print("fill the details you want to update and leave it empty if no change")

            new_info={
                "name":input("enter your new name:"),
                "pin":input("entr your new pin:"),
                "age":input("enter your age:"),
                "email":input("enter your new email:"),
                "contact":input("enter your new contact")

            }                                          

            if new_info["name"]=="":
                new_info["name"]=user[0]["name"]

            if new_info["pin"]=="":
                new_info["pin"]=user[0]["pin"] 

            if new_info["age"]=="":
                new_info["age"]=user[0]["age"]

            if new_info["email"]=="":
                new_info["email"]=user[0]["email"]

            if new_info["contact"]=="":
                new_info["contact"]=user[0]["contact"]

            new_info["accountNO"]==user[0]["accountNO"]
            new_info["balance"]==user[0]["balance"]

            if type(new_info["pin"])==str:
                new_info["pin"]=int(new_info["pin"])


            if type(new_info["age"])==str:
                new_info["age"]==int(new_info["age"])                       
                                 
            if type(new_info["contact"])==str:
                new_info["contact"]=int(new_info["contact"])

            for i in new_info:
                if new_info[i]==user[0][i]:
                    continue
                else:
                    user[0][i]=new_info[i]
            bank.__update()
            print("deatils updated successfully")            

    def deleteuser(self):
            
        accountNo=input("enter your account number:")
        pin=int(input("enter your pin:"))
        user=[]
        for i in bank.data:
            if i["accountNO"]==accountNo and i["pin"]==pin:
                user.append(i)
            if user==False:
                print("no such user exists")
            else:
                cheak=input("do u really want to delete your account(y/n):")
                if cheak=="y" or cheak=="n":
                    print("bypassed")
                else:
                    bank.data.remove(user[0])
                    bank.__update()
                    print("user deleted successfully")

print("press 1 for creating account")
print("press 2 for deposite money")
print("press 3 for withdrow money")
print("press 4 for showing details")
print("press 5 for updating details")
print("press 6 for removing records ")

user=bank()
while True:
    choice=int(input("enter your choice:"))
    if choice==0:
        print("byy")
        break

choice=int(input("enter your choice:"))
if choice==1:
    user.createaccount()

if choice==2:
    user.deositemoney()

if choice==3:
    user.withdrowmoney()

if choice==4:
    user.showdetails()

if choice==5:
    user.updatedetails()

if choice==6:
    user.deleteuser()

                





 

