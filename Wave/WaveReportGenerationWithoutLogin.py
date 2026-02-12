from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
from bs4 import BeautifulSoup
import pandas as pd
from selenium.webdriver.common.keys import Keys
import os

# Load input files
waveissues_DF = pd.read_excel("Input/Wave_Issues_Orig.xlsx")
urls_DF = pd.read_excel("Input/GetAllLinksWithoutLogin.xlsx")

# Set up Chrome options
options = webdriver.ChromeOptions()
options.add_argument('--ignore-certificate-errors')
options.add_argument('--ignore-ssl-errors')
driver = webdriver.Chrome(options=options)
driver.implicitly_wait(10)

# Initialize lists to store results
moduleList = []
severityList = []
violationsList = []
instanceList = []
notesList = []
urlsList = []
commViolationList = []

driver.maximize_window()
driver.get("https://wave.webaim.org/")

# Process each URL
for ind in urls_DF.index:
    driver.find_element(By.ID, "input_url").clear()
    driver.find_element(By.ID, "input_url").send_keys(str(urls_DF["URLs"][ind]))
    driver.find_element(By.ID, "input_url").send_keys(Keys.ENTER)

    try:
        WebDriverWait(driver, 10).until(EC.alert_is_present(), 'Timed out waiting for PA creation confirmation popup to appear.')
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
        print(f"Error processing URL {urls_DF['URLs'][ind]}: {e}")
        continue

    for uiViolation in uiViolations:
        allViolation = uiViolation.get('src')
        errViolation = allViolation.split('/')[-1]
        uiTmpList = waveissues_DF[waveissues_DF['ErrorName'].str.match(errViolation)].values.tolist()
        uiErrs.append(uiTmpList)

    counts = {}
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
                print(f"Error processing code violation: {e}")
                continue

    uiErr = list(filter(None, uiErrs))
    codeErr = list(filter(None, codeErrs))
    diffErr = [item for item in uiErr if item not in codeErr]

    for diff in diffErr:
        moduleList.append(driver.title)
        severityList.append(diff[0][1])
        violationsList.append(diff[0][2])
        instanceList.append("No code")
        notesList.append(diff[0][3])
        urlsList.append(driver.current_url)
        commViolationList.append(diff[0][4])


#import pdb
#pdb.set_trace()

# Create the output DataFrame
outputDF = pd.DataFrame({
    'Modules': moduleList,
    'Severity': severityList,
    'Violations': violationsList,
    'Instances': instanceList,
    'Notes': notesList,
    'URLs': urlsList,
    'Common violation': commViolationList
})


# Ensure the output directory exists
output_dir = "Output"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Save the DataFrame to an Excel file
output_file = os.path.join(output_dir, "GetWaveViolationReport.xlsx")
with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
    outputDF.to_excel(writer, sheet_name='Violations', index=False)

# Close the browser
driver.close()
