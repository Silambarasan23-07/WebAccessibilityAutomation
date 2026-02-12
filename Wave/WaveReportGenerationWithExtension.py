import os
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
from pandas import ExcelWriter
import pyautogui
import time

# Load data from Excel
waveissues_DF = pd.read_excel(r"Input/Wave_Issues_Orig.xlsx")
creds_DF = pd.read_excel(r"Input/LoginCred.xlsx")
urls_DF = pd.read_excel(r"Input/GetAllLinksWithLogin.xlsx")

# Chrome options
options = Options()
options.add_argument('--ignore-certificate-errors')
options.add_argument('--ignore-ssl-errors')

# Path to the extension file
extension_path = r'C:/ADA/GetallLinks/Wave/Extension/WAVE Evaluation Tool.crx'
if os.path.exists(extension_path):
    options.add_extension(extension_path)
else:
    raise FileNotFoundError(f"The extension file was not found at the specified path: {extension_path}")

# Initialize ChromeDriver
try:
    driver_path = ChromeDriverManager().install()
    print(f"ChromeDriver installed at: {driver_path}")
    driver = webdriver.Chrome(service=Service(driver_path), options=options)
except Exception as e:
    print(f"Error initializing ChromeDriver: {e}")
    raise

driver.implicitly_wait(10)
driver.maximize_window()

# Lists to store data
moduleList = []
severityList = []
violationsList = []
instanceList = []
notesList = []
urlsList = []
commViolationList = []

# Processing URLs
time.sleep(5)  # Temp

for ind in urls_DF.index:
    driver.get(str(urls_DF["URLs"][ind]))
    time.sleep(10)

    actionChains = ActionChains(driver)
    try:
        actionChains.move_to_element(driver.find_element(By.XPATH, '//body')).context_click().perform()
        pyautogui.press("w")
    except Exception as e:
        print(f"Context click error: {e}")
        continue

    try:
        WebDriverWait(driver, 5).until(EC.alert_is_present(), 'Timed out waiting for PA creation confirmation popup to appear.')
        alert = driver.switch_to.alert
        alert.accept()
        print("Alert accepted")
    except TimeoutException:
        print("No alert")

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
        print(f"Error processing page content: {e}")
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
                moduleList.append(driver.title)
                severityList.append(tmpList[0][1])
                violationsList.append(tmpList[0][2])
                notesList.append(tmpList[0][3])
                urlsList.append(driver.current_url)
                commViolationList.append(tmpList[0][4])
            except Exception as e:
                print(f"Error appending code violations: {e}")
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

# Save the results to an Excel file
outputDF = pd.DataFrame({
    'Modules': moduleList,
    'Severity': severityList,
    'Violations': violationsList,
    'Instances': instanceList,
    'Notes': notesList,
    'URLs': urlsList,
    'Common violation': commViolationList
})

output_file = r"Output/GetWaveViolationReport.xlsx"
try:
    with ExcelWriter(output_file) as writer:
        outputDF.to_excel(writer, 'Violations', index=False)
    print(f"Report saved to {output_file}")
except Exception as e:
    print(f"Error saving report: {e}")

driver.close()
