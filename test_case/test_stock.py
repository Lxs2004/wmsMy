import allure
import pytest
import os
import sys
from faker import Faker

# 获取项目根目录（假设 test_role_search.py 在 case 目录，上两级是项目根）
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)  # 把根目录加入模块搜索路径
from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import *
import logging
from api_key.apikey import ApiKey
from pytest_assume.plugin import assume
import re
from bs4 import BeautifulSoup


@allure.epic("接口测试")
class TestTree:
    def setup_method(self):
        logging.info('测试执行前')
        try:
            self.db = PyMySql()
            self.db.executeall(f'create table md_cus2 select * from md_cus')
            self.db.executeall(f'create table md_goods2 select * from md_goods')
            self.fk = Faker(locale='zh_CN')
        except Exception as e:
            logging.error(f"测试初始化失败: {str(e)}")
            if hasattr(self, 'db'):
                self.db.close()
            raise

    def teardown_method(self):
        logging.info('测试执行后')
        try:
            if hasattr(self, 'db'):
                self.db.executeall(f'truncate md_cus')
                self.db.executeall(f'truncate md_goods')
                self.db.executeall(f'insert into md_cus select * from md_cus2')
                self.db.executeall(f'insert into md_goods select * from md_goods2')
                self.db.executeall(f'drop table md_cus2')
                self.db.executeall(f'drop table md_goods2')
                self.db.close()
        except Exception as e:
            logging.error(f"测试清理失败: {str(e)}")
            if hasattr(self, 'db'):
                self.db.close()
            raise

    keHuBianMa = None
    zhongWenQch = None

    @allure.feature("添加客户")
    @pytest.mark.stock
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    def test_add_consumers(self):
        ak = None
        try:
            # 初始化工具类
            ak = ApiKey()
            # 请求接口:查询角色信息列表
            url = '/jeewms/mdCusController.do?doAdd'
            # 请求参数
            name = self.fk.name()
            datainfo = {
                'xingYeFenLei': name,
                'keHuBianMa': '66889923666',
                'keHuShuXing': 1213,
                'keHuZhuangTai': 455262,
                'zhongWenQch': 'huyaoyao6666',
            }

            res = ak.http(case_method='post', test_url=url, data=datainfo)

            with allure.step("接口返回信息校验及打印"):
                logging.info("查询客户信息列表:")
                # 响应结果：res.text
                info = res.json()
                logging.info(f'****************{info}**************')

                TestTree.keHuBianMa = datainfo['keHuBianMa']
                dy = self.db.executeall(f'select ke_hu_bian_ma from md_cus where zhong_wen_qch="huyaoyao6666"')
                logging.info(f'**************{dy}*********')

                # 断言数据库
                assume('66889923666' == dy[0][0], "客户编码数据库验证失败")
                TestTree.zhongWenQch = datainfo['zhongWenQch']

                # 断言响应信息
                msg = info['msg']
                assume(msg == '客户添加成功', "客户添加响应消息验证失败")

        except Exception as e:
            logging.error(f"测试用例 test_add_consumer_case_01 执行失败: {str(e)}")
            raise
        finally:
            if ak:
                ak.close_session()

    @allure.feature("添加商品")
    @pytest.mark.stock
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    def test_add_stock(self):
        ak = None
        try:
            # 初始化工具类
            ak = ApiKey()
            # 请求接口:查询商品信息列表
            url = '/jeewms/mdGoodsController.do?doAdd'

            # 验证前置条件
            if not TestTree.keHuBianMa or not TestTree.zhongWenQch:
                pytest.fail("前置条件不满足：客户信息未正确添加")

            # 请求参数
            datainfo = {
                'suoShuKeHu': f'{TestTree.keHuBianMa}-{TestTree.zhongWenQch}',
                'cfWenCeng': '冷藏',
                'chpShuXing': '日用',
                'gaoDanPin': 10.9,
                'shpBianMa': 3234567654123,
                'shpMingCheng': '仙人掌',
                'shlDanWei': '个',
                'jfShpLei': 10,
                'chlKongZhi': 'N',
                'chlShl': 1,
            }

            res = ak.http(case_method='post', test_url=url, data=datainfo)

            with allure.step("接口返回信息校验及打印"):
                logging.info("查询商品信息列表:")
                # 响应结果：res.text
                info = res.json()
                logging.info(f'****************{info}**************')

                dy = self.db.executeall(
                    f'select shp_ming_cheng from md_goods where suo_shu_ke_hu="{TestTree.keHuBianMa}-{TestTree.zhongWenQch}"')
                logging.info(f'**************{dy}*********')

                # 断言数据库
                assume('仙人掌' in dy[0][0], "商品名称数据库验证失败")

                # 断言响应信息
                msg = info['msg']
                assume(msg == '商品信息添加成功', "商品添加响应消息验证失败")

        except Exception as e:
            logging.error(f"测试用例 test_add_stock_case_02 执行失败: {str(e)}")
            raise
        finally:
            if ak:
                ak.close_session()

    @allure.feature("客户进货")
    @pytest.mark.stock
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    def test_purchase(self):
        ak = None
        try:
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
                assume(msg == '进货通知添加成功', "进货通知添加响应消息验证失败")

        except Exception as e:
            logging.error(f"测试用例 test_customer_purchase_case_03 执行失败: {str(e)}")
            raise
        finally:
            if ak:
                ak.close_session()