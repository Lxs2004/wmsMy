import allure
import pytest,os,sys


project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)  # 把根目录加入模块搜索路径
from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import *
import logging
from faker import Faker
from api_key.apikey import ApiKey
# assume是 Python 测试框架 pytest 的一个插件 pytest-assume 的导入语句，用于在测试中实现 "软断言"（Soft Assertion） 功能
# 它用于在测试中执行多个断言而不因单个失败而停止测试
from pytest_assume.plugin import assume
# re 是 Python 内置的正则表达式模块，用于字符串匹配和提取。
import re
# BeautifulSoup 是 Python 的一个库，用于从 HTML 或 XML 文件中提取数据--将复杂的 HTML 字符串转换为结构化的树形对象（DOM 树）
from bs4 import BeautifulSoup
fake=Faker(locale='zh-CN')

@allure.epic("接口测试")
class TestTree:

    def setup_method(self):
        logging.info('测试执行前')
        self.db = PyMySql()
        # self.db.executeall('create table wms_app_user2 select * from wms_app_user')




    def teardown_method(self):
        logging.info('测试执行后')
        # self.db.executeall('truncate wms_app_user')
        # self.db.executeall('insert into wms_app_user(id,create_name,create_by,create_date,update_name,update_by,update_date,sys_org_code,sys_company_code,appuser_code,appuser_name,approle_id,approle_code,query1,query2,query3,query4,query5,query6) select id,create_name,create_by,create_date,update_name,update_by,update_date,sys_org_code,sys_company_code,appuser_code,appuser_name,approle_id,approle_code,query1,query2,query3,query4,query5,query6 from wms_app_user2')
        # self.db.executeall('drop table wms_app_user2')
        self.db.close()

    foundid = None
    name = None
    @allure.feature("01.添加app用户")
    @allure.story("02.一般场景")
    @pytest.mark.shana
    @pytest.mark.wms_all
    # 在测试用例中使用测试环境变量
    # 添加app用户
    def test_addappuser_case(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:添加用户
        url = '/jeewms/wmsAppUserController.do'
        # 请求参数
        adddate = {
              "id": "",
              "createName": "",
              "createBy": "",
              "createDate": "",
              "updateName": "",
              "updateBy": "",
              "updateDate": "",
              "sysOrgCode": "",
              "sysCompanyCode": "",
              "query1": "",
              "query2": "",
              "query3": "",
              "query4": "",
              "query5": "",
              "query6": "",
              "doAdd": '',
              "appuserCode": fake.name(),
              "approleCode": "002"
        }
        res = ak.http(case_method='post', test_url=url, data=adddate)
        TestTree.name=adddate['appuserCode']

        with allure.step("接口返回信息校验及打印"):
            logging.info("查询角色信息列表:")
            # 响应结果：res.text
            info = res.text
            print(info)

            print(adddate['appuserCode'])
            findrole=self.db.executeall(f"select id from wms_app_user where appuser_code = '{adddate['appuserCode']}'")
            try:
                TestTree.foundid=findrole[0][0]
            except Exception as e:
                print(e)




    @allure.feature("02.编辑app用户")
    @allure.story("02.一般场景")
    @pytest.mark.shana
    @pytest.mark.wms_all
    def test_edit_user(self):
         ak = ApiKey()
         url='/jeewms/wmsAppUserController.do'
         updatedate = {
            "doUpdate": "",
            "id": TestTree.foundid,
            "createName": "管理员",
            "createBy": "admin",
            "createDate": "2025-07-03 20:33:02.0",
            "updateName": "",
            "updateBy": "",
            "updateDate": "",
            "sysOrgCode": "A05",
            "sysCompanyCode": "A05",
             "query1": "",
            "query2": "",
            "query3": "",
            "query4": "",
            "query5": "",
             "query6": "",
             "appuserCode":TestTree.name,
            "approleCode": "002"
            }
         res = ak.http(case_method='post', test_url=url, data=updatedate)
         with allure.step("接口返回信息校验及打印"):
             logging.info("编辑角色信息列表:")
             # 响应结果：res.text
             try:
                info = res.json()
                dy1 = info['msg']
                print(dy1)
             except Exception as e:
                 print(e)


    @allure.feature("03.删除app用户")
    @allure.story("02.一般场景")
    @pytest.mark.shana
    @pytest.mark.wms_all
    def test_delete_user(self):
         ak = ApiKey()
         url='/jeewms/wmsAppUserController.do'
         data={
        "doDel":"",
        "id" : TestTree.foundid
        }
         res = ak.http(case_method='post', test_url=url, data=data)
         with allure.step("接口返回信息校验及打印"):
            logging.info("删除用户信息:")
             # 响应结果：res.text
            info =res.text

            logging.info(info)

            try:
                findrole = self.db.executeall(f"select count(*) from wms_app_user where id = '{data['id']}'")
                print(findrole)
                count = findrole[0][0]
                if count == 'APP角色分配 删除成功':
                    assert count == 0
            except Exception as e:
                print(e)

