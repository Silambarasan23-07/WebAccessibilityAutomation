# -*- coding: utf-8 -*-
"""
Created on Tue Jun 30 16:26:01 2020

@author: mathivanan.chelladur
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from axe_selenium_python import Axe
import pandas as pd
from pandas import ExcelWriter
import time
import argparse
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.firefox import GeckoDriverManager
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.common.exceptions import UnexpectedAlertPresentException

def test_Web(argUrl):
    options = webdriver.ChromeOptions()
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    driver.maximize_window()
    #driver = webdriver.Firefox(service=FirefoxService(GeckoDriverManager().install()))
    urlList = []
    moduleList = []
    severityList = []
    violationList = []
    instanceList = []
    notesList = []
    commViolationList = []
    generateViolationReport = pd.DataFrame()
    issueListDF = pd.read_excel("Axe_Issues_Original.xlsx")
    urlsDF = pd.read_excel("getLinks.xlsx", header=None)
    creds_DF = pd.read_excel("LoginCred.xlsx")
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
    #driver.find_element(By.XPATH, "//h4[@style='text-align: center;' and text()='Test']").click()  # Temp
    time.sleep(5)
    #driver.find_element(By.ID, "idSIButton9").click()  # Temp
    #time.sleep(5)  # Temp
    for url in urlsDF.iloc[:, 0].tolist():
        print(url)
        driver.get(url)
        axe = Axe(driver)
        try:
            # Inject axe-core javascript into page.
            axe.inject()
            with open("js/axe.min.js", "r", encoding="utf-8") as f:
                driver.execute_script(f.read())
            # Run axe accessibility checks.
            results = axe.run()
            # violationsList = []
            violationsList = [*results["violations"], *results["incomplete"]]
            violationsLinks = {}
            for violations in violationsList:
                for nodes in violations['nodes']:
                    violationsLinks.setdefault(violations['helpUrl'], []).append(nodes['html'])
                    # violationsLinks[violations['helpUrl']]=nodes['html']
            for axeLink, htmls in violationsLinks.items():
                for html in htmls:
                    print(axeLink)
                    matchRowDF = issueListDF.loc[issueListDF['Urls'] == axeLink]
                    print(matchRowDF)
                    # matchRowDF=issueListDF['Urls'][0]
                    moduleList.append(driver.title)
                    urlList.append(url)
                    severityList.append(matchRowDF['Severity'].values[0])
                    violationList.append(matchRowDF['ViolationsList'].values[0])
                    instanceList.append(html)
                    notesList.append(matchRowDF['Notes'].values[0])
                    commViolationList.append(matchRowDF['CommonViolation'].values[0])
                    # print("No violations in "+url)
        except UnexpectedAlertPresentException:
            print(url+" : UnexpectedAlertPresentException")

    generateViolationReport["Modules"] = moduleList
    generateViolationReport["Severity"] = severityList
    generateViolationReport["Violations"] = violationList
    generateViolationReport["Instances"] = instanceList
    generateViolationReport["Notes"] = notesList
    generateViolationReport["Module Location"] = urlList
    generateViolationReport["Common Violation"] = commViolationList
    driver.close()
    writer = ExcelWriter('GetViolationsList.xlsx')
    #generateViolationReport.to_excel(writer, 'Sheet1', index=False)
    generateViolationReport.to_excel(writer, sheet_name='Sheet1', index=False)

    writer.close()
    # Assert no violations are found

parser = argparse.ArgumentParser(description="Wave - Violation report generated")
parser.add_argument("url", help="The URL to Login into the app")
args = parser.parse_args()
argUrl = args.url

test_Web(argUrl)
print("Done")
