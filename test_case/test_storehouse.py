import allure
import pytest, os, sys

# 获取项目根目录（假设 test_role_search.py 在 case 目录，上两级是项目根）
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)  # 把根目录加入模块搜索路径
from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import *
import logging
from api_key.apikey import ApiKey
# assume是 Python 测试框架 pytest 的一个插件 pytest-assume 的导入语句，用于在测试中实现 "软断言"（Soft Assertion） 功能
# 它用于在测试中执行多个断言而不因单个失败而停止测试
from pytest.plugin import assume
# re 是 Python 内置的正则表达式模块，用于字符串匹配和提取。
import re
# BeautifulSoup 是 Python 的一个库，用于从 HTML 或 XML 文件中提取数据--将复杂的 HTML 字符串转换为结构化的树形对象（DOM 树）
from bs4 import BeautifulSoup


@allure.epic("接口测试")
class TestTree:
    def setup_method(self):
        logging.info('测试执行前')
        self.db = PyMySql()

    def teardown_method(self):
        logging.info('测试执行后')
        self.db.close()


    @allure.feature("添加商品")
    @pytest.mark.addstore
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    # 在测试用例中使用测试环境变量
    def test_storehousea(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url = '/jeewms/wmImNoticeHController.do?doAdd'
        # 请求参数
        roleName = {
            'cuscodeh': '',
            'supCode': '',
            'cusCode': 100,
            'imData': '2025-07-10 20:01:01',
            'imCusCode': 2,
            'imCarNo': 3,
            'imCarDri': '黑山',
            'supName': '狐狸精',
            'areaCode': 'A库区',
            'storeCode': 'A001',
            'orderTypeCode': '01',
            'imBeizhu': '',
            'wmImNoticeIList[0].goodsCode': '4785203-西瓜-箱',
            'wmImNoticeIList[0].goodsCount': 100,
            'wmImNoticeIList[0].binPlan': 100,
            'wmImNoticeIList[0].binPre': 'N'
        }
        res = ak.http(case_method='POST', test_url=url, data=roleName)
        with allure.step("接口返回信息校验及打印"):
            logging.info("添加商品")
            info = res.json()
            msg = info['msg']
            logging.info(info)
            # 断言条数
            assume('添加成功' in msg)

            logging.info('所有断言执行完毕，汇总结果')

    @allure.feature("其他入库")
    @pytest.mark.addstore
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    # 在测试用例中使用测试环境变量
    def test_storehouseb(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url = '/jeewms/wmInQmIController.do?doAdd'
        # 请求参数
        roleName = {
            'id': '',
            'imNoticeItem': 'ff80808197d85d4c0197f43661ee0a31',
            'binSta': 'N',
            'imNoticeId': 'RK20250710-0018',
            'goodsId': '4785203',
            'qmOkQuaty': 100,
            'qmOkQuat': 100,
            'binId': '001',
            'proData': '2025-07-10',
            'goodsBatch': '2025-07-10',
            'recDeg': 12,
            'itemText': '良品',
            'tinId': 'A',
            'baseInGoodscount': '20kg'
        }
        res = ak.http(case_method='POST', test_url=url, data=roleName)
        with allure.step("接口返回信息校验及打印"):
            logging.info("其他入库")
            info = res.json()
            logging.info(info)

            logging.info('所有断言执行完毕，汇总结果')

    @allure.feature("批量收货")
    @pytest.mark.addstore
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    # 在测试用例中使用测试环境变量
    def test_storehousec(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url = '/jeewms/wmInQmIController.do?dotoup'
        # 请求参数
        roleName = {
            'id': 'ff80808197d85d4c0197f40baef40923'
        }
        res = ak.http(case_method='POST', test_url=url, data=roleName)
        with allure.step("接口返回信息校验及打印"):
            logging.info("批量收货")
            info = res.text
            logging.info(info)

            logging.info('所有断言执行完毕，汇总结果')

    @allure.feature("库存查询")
    @pytest.mark.addstore
    @pytest.mark.wms_all
    @pytest.mark.order(4)
    # 在测试用例中使用测试环境变量
    def test_storehoused(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url = '/jeewms/wvStockController.do?dosttkczy'
        # 请求参数
        roleName = {
            'id': '002A47852032025-07-10'
        }
        res = ak.http(case_method='POST', test_url=url, data=roleName)
        with allure.step("接口返回信息校验及打印"):
            logging.info("批量收货")
            info = res.text
            logging.info(info)

            logging.info('所有断言执行完毕，汇总结果')
