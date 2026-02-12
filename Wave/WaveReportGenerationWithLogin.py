"""from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
import time
import pyautogui
from bs4 import BeautifulSoup
import pandas as pd
from pandas import ExcelWriter
import argparse
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium import webdriver

parser = argparse.ArgumentParser(description="Wave - Violation report generated")
parser.add_argument("url", help="The URL to Login into the app")
args = parser.parse_args()
argUrl = args.url

waveissues_DF=pd.read_excel("Input\Wave_Issues_Orig.xlsx")
creds_DF=pd.read_excel("Input/LoginCred.xlsx")
urls_DF=pd.read_excel("Input/GetAllLinksWithLogin.xlsx")

#chrome_options = Options()
#chrome_options.add_extension('Extension/WAVE Evaluation Tool.crx')
#driver = webdriver.Chrome(options=chrome_options)
# --- Firefox Setup ---
edge_options = EdgeOptions()
edge_options.add_extension('Extension/WAVE Evaluation Tool.crx')  # NOTE: this might not work in Edge
driver = webdriver.Edge(options=edge_options)

driver.implicitly_wait(10)
driver.maximize_window()

moduleList=[]
severityList=[]
violationsList=[]
instanceList=[]
notesList=[]
urlsList=[]
commViolationList=[]

driver.get(argUrl)
time.sleep(5)
if str(creds_DF['Login Type'][0])=='Three' or str(creds_DF['Login Type'][0])=='Four':
    driver.find_element(By.XPATH, str(creds_DF['Object'][4])).click()
driver.find_element(By.XPATH, str(creds_DF['Object'][0])).send_keys(str(creds_DF['Input'][0]))
if str(creds_DF['Login Type'][0])=='Two' or str(creds_DF['Login Type'][0])=='Four':
    driver.find_element(By.XPATH, str(creds_DF['Object'][3])).click()
driver.find_element(By.XPATH, str(creds_DF['Object'][1])).send_keys(str(creds_DF['Input'][1]))
driver.find_element(By.XPATH, str(creds_DF['Object'][2])).click()
time.sleep(5)
#driver.find_element(By.XPATH, str(creds_DF['Object'][3])).click() #Temp

#time.sleep(5) #Temp
for ind in urls_DF.index:
    driver.get(str(urls_DF["URLs"][ind]))
    time.sleep(10)

    actionChains = ActionChains(driver)
    actionChains.move_to_element(driver.find_element(By.XPATH, '//div[@class="css-18ua1mq"]')).context_click().perform()
    pyautogui.press("w")

    try:
        WebDriverWait(driver, 5).until(EC.alert_is_present(),
                                        'Timed out waiting for PA creation ' +
                                        'confirmation popup to appear.')

        alert = driver.switch_to.alert
        alert.accept()
        print("alert accepted")
    except TimeoutException:
        print("no alert")

    time.sleep(5)
    try:
        uiPage = driver.execute_script("return document.documentElement.outerHTML")
        uiSoup = BeautifulSoup(uiPage, "html.parser")
        uiViolations=uiSoup.findAll("img", {"class":"wave5icon"})

        driver.find_element(By.ID, "wave5codetoggle").click()
        time.sleep(2)
        codePage=driver.execute_script("return document.documentElement.outerHTML")
        codeSoup = BeautifulSoup(codePage, "html.parser")
        waveHTML=codeSoup.find("div", {"id": "wave5code"})

        codeViolations=waveHTML.findChildren("img", recursive=True)
        codeErrs=[]
        uiErrs=[]
    except Exception as e:
        print(e)
        continue

    for uiViolation in uiViolations:
        allViolation=uiViolation.get('src')
        errViolation=allViolation.split('/')[-1]
        uiTmpList = waveissues_DF[waveissues_DF['ErrorName'].str.match(errViolation)].values.tolist()
        uiErrs.append(uiTmpList)

    counts=dict()
    for codeViolation in codeViolations:
        allViolation=codeViolation.get('src')
        errViolation=allViolation.split('/')[-1]
        tmpList=waveissues_DF[waveissues_DF['ErrorName'].str.match(errViolation)].values.tolist()
        codeErrs.append(tmpList)
        counts[codeViolation['alt']] = counts.get(codeViolation['alt'], 0) + 1
        if tmpList:
            try:
                index=counts[codeViolation['alt']]-1
                element = driver.find_elements(By.XPATH, "//img[@alt='" + codeViolation['alt'] + "']")[index]
                parentElement = element.find_element(By.XPATH,'..')
                instanceList.append(parentElement.text)
                #actions.move_to_element(element).perform()
                #element.click()
                #instanceList.append(driver.find_element_by_xpath("//*[@class='selectedcode']").text)
                moduleList.append(driver.title)
                severityList.append(tmpList[0][1])
                violationsList.append(tmpList[0][2])
                notesList.append(tmpList[0][3])
                urlsList.append(driver.current_url)
                commViolationList.append(tmpList[0][4])
            except Exception as e:
                print(e)
                continue

    uiErr = list(filter(None, uiErrs))
    codeErr = list(filter(None, codeErrs))
    diffErr = [item for item in uiErr if not item in codeErr]
    print(len(uiErr))
    print(len(codeErr))
    for diff in diffErr:
        moduleList.append(driver.title)
        severityList.append(diff[0][1])
        violationsList.append(diff[0][2])
        instanceList.append("No code")
        notesList.append(diff[0][3])
        urlsList.append(driver.current_url)
        commViolationList.append(diff[0][4])

outputDF=pd.DataFrame()
outputDF['Modules']=moduleList
outputDF['Severity']=severityList
outputDF['Violations']=violationsList
outputDF['Instances']=instanceList
outputDF['Notes']=notesList
outputDF['URLs']=urlsList
outputDF['Common violation']=commViolationList

writer=ExcelWriter("Output/GetWaveViolationReport.xlsx")
#outputDF.to_excel(writer,'Violations',index=False)
outputDF.to_excel(writer, sheet_name='Violations', index=False)

writer.close()


#res = list(filter(None, violList))
#print(len(res))
driver.close()"""

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
import time
import pyautogui
from bs4 import BeautifulSoup
import pandas as pd
from pandas import ExcelWriter
import argparse
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium import webdriver

parser = argparse.ArgumentParser(description="Wave - Violation report generated")
parser.add_argument("url", help="The URL to Login into the app")
args = parser.parse_args()
argUrl = args.url

waveissues_DF = pd.read_excel("Input\Wave_Issues_Orig.xlsx")
creds_DF = pd.read_excel("Input/LoginCred.xlsx")
urls_DF = pd.read_excel("Input/GetAllLinksWithLogin.xlsx")

#chrome_options = Options()
#chrome_options.add_extension('Extension/WAVE Evaluation Tool.crx')
#driver = webdriver.Chrome(options=chrome_options)
edge_options = EdgeOptions()
edge_options.add_extension('Extension/WAVE Evaluation Tool.crx')  # NOTE: this might not work in Edge
driver = webdriver.Edge(options=edge_options)

driver.implicitly_wait(10)
driver.maximize_window()


moduleList = []
severityList = []
violationsList = []
instanceList = []
notesList = []
urlsList = []
commViolationList = []

driver.get(argUrl)
time.sleep(5)
if str(creds_DF['Login Type'][0]) == 'Three' or str(creds_DF['Login Type'][0]) == 'Four':
    driver.find_element(By.XPATH, str(creds_DF['Object'][4])).click()
driver.find_element(By.XPATH, str(creds_DF['Object'][0])).send_keys(str(creds_DF['Input'][0]))
if str(creds_DF['Login Type'][0]) == 'Two' or str(creds_DF['Login Type'][0]) == 'Four':
    driver.find_element(By.XPATH, str(creds_DF['Object'][3])).click()
driver.find_element(By.XPATH, str(creds_DF['Object'][1])).send_keys(str(creds_DF['Input'][1]))
driver.find_element(By.XPATH, str(creds_DF['Object'][2])).click()
time.sleep(5)
# driver.find_element(By.XPATH, str(creds_DF['Object'][3])).click() #Temp

# time.sleep(5) #Temp
for ind in urls_DF.index:
    driver.get(str(urls_DF["URLs"][ind]))
    time.sleep(10)

    actionChains = ActionChains(driver)
    actionChains.move_to_element(
        driver.find_element(By.XPATH, '//div[@class="css-18ua1mq"]')).context_click().perform()
    pyautogui.press("w")

    try:
        WebDriverWait(driver, 5).until(EC.alert_is_present(),
                                       'Timed out waiting for PA creation ' +
                                       'confirmation popup to appear.')

        alert = driver.switch_to.alert
        alert.accept()
        print("alert accepted")
    except TimeoutException:
        print("no alert")

    time.sleep(5)
    try:
        uiPage = driver.execute_script("return document.documentElement.outerHTML")
        uiSoup = BeautifulSoup(uiPage, "html.parser")
        uiViolations = uiSoup.findAll("img", {"class": "wave5icon"})

        driver.find_element(By.ID, "wave5codetoggle").click()
        time.sleep(2)
        codePage = driver.execute_script("return document.documentElement.outerHTML")
        codeSoup = BeautifulSoup(codePage, "html.parser")
        waveHTML = codeSoup.find("div", {"id": "wave5code"})

        codeViolations = waveHTML.findChildren("img", recursive=True)
        codeErrs = []
        uiErrs = []
    except Exception as e:
        print(e)
        continue

    for uiViolation in uiViolations:
        allViolation = uiViolation.get('src')
        errViolation = allViolation.split('/')[-1]
        uiTmpList = waveissues_DF[waveissues_DF['ErrorName'].str.match(errViolation)].values.tolist()
        uiErrs.append(uiTmpList)

    counts = dict()
    for codeViolation in codeViolations:
        allViolation = codeViolation.get('src')
        errViolation = allViolation.split('/')[-1]
        tmpList = waveissues_DF[waveissues_DF['ErrorName'].str.match(errViolation)].values.tolist()
        codeErrs.append(tmpList)
        counts[codeViolation['alt']] = counts.get(codeViolation['alt'], 0) + 1
        if tmpList:
            try:
                index = counts[codeViolation['alt']] - 1
                element = driver.find_elements(By.XPATH, "//img[@alt='" + codeViolation['alt'] + "']")[index]
                parentElement = element.find_element(By.XPATH, '..')
                instanceList.append(parentElement.text)
                # actions.move_to_element(element).perform()
                # element.click()
                # instanceList.append(driver.find_element_by_xpath("//*[@class='selectedcode']").text)
                moduleList.append(driver.title)
                severityList.append(tmpList[0][1])
                violationsList.append(tmpList[0][2])
                notesList.append(tmpList[0][3])
                urlsList.append(driver.current_url)
                commViolationList.append(tmpList[0][4])
            except Exception as e:
                print(e)
                continue

    uiErr = list(filter(None, uiErrs))
    codeErr = list(filter(None, codeErrs))
    diffErr = [item for item in uiErr if not item in codeErr]
    print(len(uiErr))
    print(len(codeErr))
    for diff in diffErr:
        moduleList.append(driver.title)
        severityList.append(diff[0][1])
        violationsList.append(diff[0][2])
        instanceList.append("No code")
        notesList.append(diff[0][3])
        urlsList.append(driver.current_url)
        commViolationList.append(diff[0][4])

outputDF = pd.DataFrame()
outputDF['Modules'] = moduleList
outputDF['Severity'] = severityList
outputDF['Violations'] = violationsList
outputDF['Instances'] = instanceList
outputDF['Notes'] = notesList
outputDF['URLs'] = urlsList
outputDF['Common violation'] = commViolationList

writer = ExcelWriter("Output/GetWaveViolationReport.xlsx")
# outputDF.to_excel(writer,'Violations',index=False)
outputDF.to_excel(writer, sheet_name='Violations', index=False)

writer.close()

# res = list(filter(None, violList))
# print(len(res))
driver.close()