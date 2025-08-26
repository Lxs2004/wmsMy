import allure
import pytest,os,sys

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
from pytest_assume.plugin import assume
# re 是 Python 内置的正则表达式模块，用于字符串匹配和提取。
import re
# BeautifulSoup 是 Python 的一个库，用于从 HTML 或 XML 文件中提取数据--将复杂的 HTML 字符串转换为结构化的树形对象（DOM 树）
from bs4 import BeautifulSoup
from faker import Faker


@allure.epic("添加客户-添加商品-其他入库")
class TestTree:
    khbianma = None
    shpbianma=None
    imcardri = None
    spid = None
    spnotice = None
    shpmingcheng = None


    def setup_method(self):
        logging.info('测试执行前')
        self.db = PyMySql()
        self.fk = Faker(locale='zh_CN')



    def teardown_method(self):
        logging.info('测试执行后')
        self.db.close()

    @allure.feature("01.添加客户")
    @pytest.mark.bulk_receipt
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    # 在测试用例中使用测试环境变量
    def test_addcustomers(self):
        logging.info('开始备份数据')
        self.db.exec("CREATE TABLE md_cus_back SELECT * FROM md_cus")
        self.db.exec("CREATE TABLE wm_im_notice_h_back SELECT * FROM wm_im_notice_h")

        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询信息列表
        url = '/jeewms/mdCusController.do'

        BianMa=self.fk.random_number(digits=5)
        zhongWenQch = self.fk.name()
        # 请求参数
        data = {
                "doAdd": "",
                "xingYeFenLei": "wwp",
                "keHuBianMa": BianMa,
                "keHuShuXing": "10",
                "keHuZhuangTai": "5",
                "zhongWenQch": f"刘{zhongWenQch}",
                "zhuJiMa": "",
                "yingYeZhiZhao": "",
                "diZhi": "北京",
                "zhuLianXiRen": "刘大豆",
                "dianHua": "",
                "shouJi": "13623679867",
        }
        res = ak.http(case_method='post', test_url=url, data=data)
        with allure.step("接口返回信息校验及打印"):
            logging.info("查询客户信息列表:")
            # 响应结果：res.text
            info = res.text
            logging.info(info)

            # 断言响应结果：
            assume("客户添加成功" in info, "断言添加客户失败")

            TestTree.khbianma=data['keHuBianMa']
            logging.info(f'客户编码：{TestTree.khbianma}')

            zhongWenQch = self.db.executeall(f"SELECT zhong_wen_qch FROM md_cus WHERE ke_hu_bian_ma LIKE '%{data['keHuBianMa']}%'")
            logging.info(f'该客户中文全称为：{zhongWenQch[0][0]}')
            assume(data['zhongWenQch'] in str(zhongWenQch[0][0]), f"该客户：{data['zhongWenQch']}-添加失败")
            logging.info(f'断言成功：该客户：{zhongWenQch[0][0]}添加成功')

    @allure.feature("客户进货")
    @pytest.mark.bulk_receipt
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    # 在测试用例中使用测试环境变量
    def test_customer_purchase(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url = '/jeewms/wmImNoticeHController.do?doAdd'
        # 请求参数
        datainfo = {
            'cusCode': "23465467654121",
            'imData': '2025-07-03 18:58:11',
            'imCusCode': '666388821121',
            'imCarNo': 23786764312121,
            'imCarDri': '京东集团有限公司',
            'supName': '蜜雪冰城',
            'areaCode': 'A库区',
            'storeCode': '02',
            'imBeizhu': 123456,
            'wmImNoticeIList[0].goodsCode': '689-煎饼果子-个',
            'wmImNoticeIList[0].goodsCount': 1,
            'wmImNoticeIList[0].binPre': 'I',
        }
        res = ak.http(case_method='post', test_url=url, data=datainfo)
        with allure.step("接口返回信息校验及打印"):
            logging.info("查询客户进货信息列表:")
            # 响应结果：res.text
            info = res.json()
            logging.info(f'****************{info}**************')
            # 断言响应信息
            msg = info['msg']
            assume(msg == '进货通知添加成功')



    @allure.feature("批量收货")
    @pytest.mark.bulk_receipt
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    def test_wmInQmIController(self):
        ak = None
        try:

            ak = ApiKey()
            url = '/jeewms/wmInQmIController.do?doAdd'

            roleName = {
                'imNoticeItem': TestTree.spid,
                'binSta': 'N',
                'imNoticeId': TestTree.spnotice,
                'goodsId': TestTree.shpmingcheng,
                'qmOkQuaty': '5000',
                'qmOkQuat': '5000',
                'itemText': '良品',
                'tinId': 'A'
            }

            res = ak.http(case_method='POST', test_url=url, data=roleName)

            with allure.step("接口返回信息校验及打印"):
                logging.info("批量收货")
                info = res.text
                logging.info(f"接口返回: {info}")

                # 这里可以添加更多断言
                # 例如检查返回内容是否包含预期字符串

        except Exception as e:
            logging.error(f'测试用例执行失败: {str(e)}')
            if ak:
                # 可以在这里添加错误截图或更多诊断信息
                pass
            raise

    @allure.feature("收货登记")
    @pytest.mark.bulk_receipt
    @pytest.mark.wms_all
    @pytest.mark.order(4)
    # 在测试用例中使用测试环境变量
    def test_receipt_registration(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url = '/jeewms/wmInQmIController.do?dotoup'
        # 请求参数
        datainfo = {
            "id" : "ff808081903d8cca0190a9b55f9104d2"
        }
        res = ak.http(case_method='post', test_url=url, data=datainfo)
        with allure.step("接口返回信息校验及打印"):
            logging.info("查询客户进货信息列表:")
            # 响应结果：res.text
            info = res.json()
            logging.info(f'****************{info}**************')
            # 断言响应信息
            msg = info['msg']
            assume('success' in msg)

    @allure.feature("库存查询")
    @pytest.mark.bulk_receipt
    @pytest.mark.wms_all
    @pytest.mark.order(5)
    # 在测试用例中使用测试环境变量
    def test_inventory_inquiry(self):
        # 初始化工具类
        ak = ApiKey()
        # 请求接口:查询角色信息列表
        url ='/jeewms/cgReportController.do?datagrid&configId=wm_stock'
        # 请求参数
        datainfo = {
            "shp_ming_cheng": "大西瓜",
            "page": 1,
            "rows": 10
        }
        res = ak.http(case_method='post', test_url=url, data=datainfo)
        with allure.step("接口返回信息校验及打印"):
            logging.info("查询客户进货信息列表:")
            # 响应结果：res.text
            info = res.json()
            logging.info(f'****************{info}**************')
            # 断言响应信息
            msg = info['msg']
            assume('大西瓜' in msg)

            logging.info('开始初始化接口')
            self.db.exec("INSERT INTO md_cus select * FROM md_cus_back")
            self.db.exec("INSERT INTO wm_im_notice_h select * FROM wm_im_notice_h_back")

            logging.info('开始删除备份数据')
            self.db.exec("drop table md_cus_back")
            self.db.exec("drop table wm_im_notice_h_back")








