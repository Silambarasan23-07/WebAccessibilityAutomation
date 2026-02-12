from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.firefox import GeckoDriverManager
from axe_selenium_python import Axe
import pandas as pd
from pandas import ExcelWriter
import time


def test_Web():
    options = webdriver.ChromeOptions()
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    driver.maximize_window()
    #driver = webdriver.Firefox(service=FirefoxService(GeckoDriverManager().install()))
    #driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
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
    #creds_DF = pd.read_excel("LoginCred.xlsx")

    for url in urlsDF.iloc[:, 0].tolist():
        print(url)
        driver.get(url)
        axe = Axe(driver)
        # Inject axe-core javascript into page.
        axe.inject()
        with open("js/axe.min.js", "r", encoding="utf-8") as f:
            driver.execute_script(f.read())
        # Run axe accessibility checks.
        results = axe.run()
        violationsList = []
        violationsList = results["violations"] + results["incomplete"]
        violationsLinks = {}
        print(violationsList)
        for violations in violationsList:
            for nodes in violations['nodes']:
                violationsLinks.setdefault(violations['helpUrl'], []).append(nodes['html'])
                # violationsLinks[violations['helpUrl']]=nodes['html']

        for axeLink, htmls in violationsLinks.items():
            for html in htmls:
                #print(axeLink)
                print(f"Axe Link: {axeLink}")
                matchRowDF = issueListDF.loc[issueListDF['Urls'] == axeLink]
                #print(matchRowDF)
                print(f"matchRowDF: {matchRowDF}")
                # matchRowDF=issueListDF['Urls'][0]
                moduleList.append(driver.title)
                urlList.append(url)
                severityList.append(matchRowDF['Severity'].values[0])
                violationList.append(matchRowDF['ViolationsList'].values[0])
                instanceList.append(html)
                notesList.append(matchRowDF['Notes'].values[0])
                commViolationList.append(matchRowDF['CommonViolation'].values[0])
                    #print("No violations in "+url)


    generateViolationReport["Modules"] = moduleList
    generateViolationReport["Severity"] = severityList
    generateViolationReport["Violations"] = violationList
    generateViolationReport["Instances"] = instanceList
    generateViolationReport["Notes"] = notesList
    generateViolationReport["Module Location"] = urlList
    generateViolationReport["Common Violation"] = commViolationList
    driver.close()
    writer = ExcelWriter('GetViolationsList.xlsx')
    generateViolationReport.to_excel(excel_writer=writer, sheet_name='Sheet1', index=False)
    writer.close()
    # Assert no violations are found


test_Web()
print("Done")