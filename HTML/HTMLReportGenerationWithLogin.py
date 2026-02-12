from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import pandas as pd
from pandas import ExcelWriter
import argparse

parser = argparse.ArgumentParser(description="Wave - Violation report generated")
parser.add_argument("url", help="The URL to Login into the app")
args = parser.parse_args()
argUrl = args.url

waveissues_DF = pd.read_excel("Input\HTML_Issues_Orig.xlsx")
creds_DF = pd.read_excel("Input\LoginCred.xlsx")
urls_DF = pd.read_excel("Input\GetAllLinksWithLogin.xlsx")

moduleList = []
severityList = []
violationsList = []
instanceList = []
notesList = []
urlsList = []
commViolationList = []

options = webdriver.ChromeOptions()
options.add_argument('--ignore-certificate-errors')
options.add_argument('--ignore-ssl-errors')
driver = webdriver.Chrome(options=options)
driver.implicitly_wait(10)
driver.maximize_window()
driver.get(argUrl)
time.sleep(5)
if str(creds_DF['Login Type'][0]) == 'Three' or str(creds_DF['Login Type'][0]) == 'Four':
    driver.find_element(By.XPATH, str(creds_DF['Object'][4])).click()
driver.find_element(By.XPATH, str(creds_DF['Object'][0])).send_keys(str(creds_DF['Input'][0]))
if str(creds_DF['Login Type'][0]) == 'Two' or str(creds_DF['Login Type'][0]) == 'Four':
    driver.find_element(By.XPATH, str(creds_DF['Object'][3])).click()
driver.find_element(By.XPATH, str(creds_DF['Object'][1])).send_keys(str(creds_DF['Input'][1]))
time.sleep(2)
driver.find_element(By.XPATH, str(creds_DF['Object'][2])).click()
time.sleep(5)
# driver.find_element(By.XPATH, "//h4[@style='text-align: center;' and text()='Test']").click()  # Temp
# time.sleep(5)
# driver.find_element(By.ID,"idSIButton9").click() #Temp
# time.sleep(5) #Temp

for ind in urls_DF.index:
    driver.get(str(urls_DF["URLs"][ind]))

    try:
        WebDriverWait(driver, 5).until(EC.alert_is_present(),
                                       'Timed out waiting for PA creation ' +
                                       'confirmation popup to appear.')

        alert = driver.switch_to.alert
        alert.accept()
        print("alert accepted")
    except TimeoutException:
        print("no alert")

    driver.execute_script(
        'javascript:(function() {var _p=\'//squizlabs.github.io/HTML_CodeSniffer/build/\';var _i=function(s,cb) {var sc=document.createElement(\'script\');sc.onload = function() {sc.onload = null;sc.onreadystatechange = null;cb.call(this);};sc.onreadystatechange = function(){if(/^(complete|loaded)$5/.test(this.readyState) === true){sc.onreadystatechange = null;sc.onload();}};sc.src=s;if (document.head) {document.head.appendChild(sc);} else {document.getElementsByTagName(\'head\')[0].appendChild(sc);}}; var options={path:_p};_i(_p+\'HTMLCS.js\',function(){HTMLCSAuditor.run(\'WCAG2AA\',null,options);});})();')
    time.sleep(5)
    try:
        count = int(driver.find_element(By.XPATH, '//*[@id="HTMLCS-settings-issue-count"]/div[1]/div/strong').text)
        driver.find_element(By.XPATH, '//*[@id="HTMLCS-settings-issue-count"]/div[2]/label/span').click()
        driver.find_element(By.ID, 'HTMLCS-settings-view-report').click()
        driver.find_element(By.XPATH, '//*[@id="HTMLCS-msg-0"]/span[2]').click()
        time.sleep(2)
    except Exception as e:
        print(e)
        continue
    for i in range(0, count):
        note = driver.find_element(By.XPATH, '//*[@id="HTMLCS-msg-detail-' + str(i) + '"]/div[1]/div[1]').get_attribute(
            "textContent")
        tech = driver.find_element(By.XPATH,
                                   '//*[@id="HTMLCS-msg-detail-' + str(i) + '"]/div[1]/div[2]/a[2]').get_attribute(
            "textContent")
        code = driver.find_element(By.XPATH,
                                   '//*[@id="HTMLCS-msg-detail-' + str(i) + '"]/div[(.)]/div[2]/strong').get_attribute(
            "textContent")
        tmpList = waveissues_DF[waveissues_DF['Violation number'].str.match(tech)].values.tolist()
        moduleList.append(driver.title)
        violationsList.append(tmpList[0][2])
        severityList.append(tmpList[0][4])
        notesList.append(note)
        urlsList.append(driver.current_url)
        instanceList.append(code)
        commViolationList.append(tmpList[0][3])

outputDF = pd.DataFrame()
outputDF['Modules'] = moduleList
outputDF['Severity'] = severityList
outputDF['Violations'] = violationsList
outputDF['Instances'] = instanceList
outputDF['Notes'] = notesList
outputDF['URLs'] = urlsList
outputDF['Common violation'] = commViolationList

writer = ExcelWriter("Output\GetHTMLViolationReport.xlsx")
# outputDF.to_excel(writer,'Violations',index=False)
outputDF.to_excel(writer, sheet_name='Violations', index=False)

writer.close()
driver.close()