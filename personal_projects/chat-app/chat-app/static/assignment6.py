from selenium import webdriver
import smtplib 
from email.mime.multipart import MIMEMultipart 
from email.mime.text import MIMEText 
import webbrowser
import time

#function to send mail
def send_mail(subject,message):
   sender="mayur.kukreja@techinfini.com"
   reciver="mayur.kukreja@techinfini.com"
   msg=MIMEMultipart()
   msg['From']=sender
   msg['To']=reciver
   msg['Subject']=subject
   body=message
   msg.attach(MIMEText(body, 'plain')) 
   s = smtplib.SMTP('smtp.gmail.com', 587) 
   s.starttls() 
   s.login(sender, "Mayur@987")
   text = msg.as_string() 
   s.sendmail(sender,reciver,text) 
   s.quit() 

#functon to open link
def open_browser(urls):
      for url in urls:
        webbrowser.open_new_tab(url)
        time.sleep(3)


#function to validate input
def check_input(input):
    if(input==1):
        return True
    else:
        return False

def main():
    input_number=input("press 1 for open browser\n")
    input_number=int(input_number)
    check=check_input(input_number)
    while(check!=True):
         input_number=input("please enter valid input\n")
         input_number=int(input_number)
         check=check_input(input_number)
        
    send_mail("Task Started","Your task is in Queue it will be executed shortly")
    urls=["https://chat.google.com/","https://intranet.techinfini.in/","https://google.com/"]
    open_browser(urls)
    send_mail("Task Completed","Your task is successfully executed")

main()

