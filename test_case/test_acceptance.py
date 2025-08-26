import allure
import pytest
import os
import sys
import logging

import requests
from pytest_assume.plugin import assume
import re
from bs4 import BeautifulSoup

# 获取项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import *
from api_key.apikey import ApiKey


@allure.epic("接口测试")
class TestTree:
    def setup_method(self):
        logging.info('测试执行前')
        try:
            self.db = PyMySql()
            # 创建备份表
            self.db.executeall(f'create table md_goods2 select * from md_goods')
            self.db.executeall(f'create table wm_im_notice_h2 select * from wm_im_notice_h')
            self.db.executeall(f'create table wm_im_notice_i2 select * from wm_im_notice_i')
        except Exception as e:
            logging.error(f"测试初始化失败: {str(e)}")
            if hasattr(self, 'db'):
                self.db.close()
            raise

    def teardown_method(self):
        logging.info('测试执行后')
        try:
            if hasattr(self, 'db'):
                # 恢复数据
                self.db.executeall(f'truncate md_goods')
                self.db.executeall(f'truncate wm_im_notice_h')
                self.db.executeall(f'truncate wm_im_notice_i')
                self.db.executeall(f'insert into md_goods select * from md_goods2')
                self.db.executeall(f'insert into wm_im_notice_h select * from wm_im_notice_h2')
                self.db.executeall(f'insert into wm_im_notice_i select * from wm_im_notice_i2')
                # 删除备份表
                self.db.executeall(f'drop table md_goods2')
                self.db.executeall(f'drop table wm_im_notice_h2')
                self.db.executeall(f'drop table wm_im_notice_i2')
                self.db.close()
        except Exception as e:
            logging.error(f"测试清理失败: {str(e)}")
            if hasattr(self, 'db'):
                self.db.close()
            raise

    shpmingcheng = None
    shpbianma = None

    @allure.feature("添加商品")
    @pytest.mark.addacceptance
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    def test_rolesearch(self):
        ak = None
        try:
            # 初始化工具类
            ak = ApiKey()
            # 请求接口
            url = '/jeewms/mdGoodsController.do?doAdd'
            roleName = {
                'suoShuKeHu': '002',
                'cfWenCeng': '冷藏',
                'chpShuXing': '日用',
                'gaoDanPin': '12.0',
                'shpBianMa': '661',
                'shpBianMakh': '456',
                'shpTiaoMa': '678',
                'shpGuiGe': '合格',
                'ppTuPian': '猪猪牌',
                'sku': '无',
                'shpMingCheng': '小瓜',
                'ywMingCheng': 'yyw',
                'shlDanWei': '个',
                'zhlKg': '1kg',
                'jfShpLei': '10',
                'chlKongZhi': 'N',
                'chlShl': '1',
                'minStock': '1000'
            }

            res = ak.http(case_method='POST', test_url=url, data=roleName)
            res.raise_for_status()  # 检查HTTP请求是否成功

            with allure.step("接口返回信息校验及打印"):
                logging.info("添加商品")
                info = res.json()
                msg = info.get('msg', '')
                logging.info(info)

                # 查询数据库
                sjk = self.db.executeall(f'select shp_ming_cheng from md_goods where shp_ming_cheng="小瓜"')
                sjk2 = self.db.executeall(f'select shp_bian_ma from md_goods where shp_ming_cheng="小瓜"')

                if not sjk or not sjk2:
                    raise AssertionError("数据库查询结果为空")

                TestTree.shpmingcheng = sjk[0][0]
                TestTree.shpbianma = sjk2[0][0]

                # 断言
                assume('添加成功' in msg)
                assume('小瓜' in TestTree.shpmingcheng)

                logging.info('所有断言执行完毕，汇总结果')

        except requests.exceptions.RequestException as e:
            logging.error(f"API请求失败: {str(e)}")
            pytest.fail(f"API请求失败: {str(e)}")
        except ValueError as e:
            logging.error(f"JSON解析失败: {str(e)}")
            pytest.fail(f"JSON解析失败: {str(e)}")
        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            pytest.fail(f"测试用例执行失败: {str(e)}")
        finally:
            if ak:
                ak.close_session()

    imcardri = None
    spid = None
    spnotice = None

    @allure.feature("其他入库")
    @pytest.mark.addacceptance
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    def test_rolesearch(self):
        ak = None
        try:
            # 检查前置条件
            if not TestTree.shpmingcheng:
                pytest.skip("前置测试用例未成功执行，跳过此测试")

            # 初始化工具类
            ak = ApiKey()
            # 请求接口
            url = '/jeewms/wmImNoticeHController.do?doAdd'
            roleName = {
                'cusCode': '002',
                'imData': '2025-07-03 16:51:09',
                'imCusCode': '1234',
                'imCarNo': '2345',
                'imCarDri': '黑山',
                'supName': '蜜雪冰城',
                'areaCode': 'A库区',
                'storeCode': '345',
                'orderTypeCode': '09',
                'wmImNoticeIList[0].goodsCode': TestTree.shpmingcheng,
                'wmImNoticeIList[0].goodsCount': '5000',
                'wmImNoticeIList[0].binPre': 'N'
            }

            res = ak.http(case_method='POST', test_url=url, data=roleName)
            res.raise_for_status()

            with allure.step("接口返回信息校验及打印"):
                logging.info("其他入库")
                info = res.json()
                msg = info.get('msg', '')
                logging.info(info)

                # 查询数据库
                sjk = self.db.executeall(f'select im_car_dri from wm_im_notice_h where im_car_dri="黑山"')
                sjk2 = self.db.executeall(f'select id from wm_im_notice_h where im_car_dri="黑山"')
                sjk3 = self.db.executeall(f'select notice_id from wm_im_notice_h where im_car_dri="黑山"')

                if not sjk or not sjk2 or not sjk3:
                    raise AssertionError("数据库查询结果为空")

                TestTree.imcardri = sjk[0][0]
                TestTree.spid = sjk2[0][0]
                TestTree.spnotice = sjk3[0][0]

                # 断言
                assume('添加成功' in msg)
                assume('黑山' in TestTree.imcardri)

                logging.info('所有断言执行完毕，汇总结果')

        except requests.exceptions.RequestException as e:
            logging.error(f"API请求失败: {str(e)}")
            pytest.fail(f"API请求失败: {str(e)}")
        except ValueError as e:
            logging.error(f"JSON解析失败: {str(e)}")
            pytest.fail(f"JSON解析失败: {str(e)}")
        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            pytest.fail(f"测试用例执行失败: {str(e)}")
        finally:
            if ak:
                ak.close_session()

    goodsname = None

    @allure.feature("批量收货")
    @pytest.mark.addacceptance
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    def test_rolesearch(self):
        ak = None
        try:
            # 检查前置条件
            if not TestTree.spid or not TestTree.spnotice:
                pytest.skip("前置测试用例未成功执行，跳过此测试")

            # 初始化工具类
            ak = ApiKey()
            # 请求接口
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
            res.raise_for_status()

            with allure.step("接口返回信息校验及打印"):
                logging.info("批量收货")
                info = res.text
                logging.info(info)

                # 这里可以根据实际需要添加断言
                # 例如检查返回的HTML中是否包含某些关键信息
                soup = BeautifulSoup(info, 'html.parser')
                # 假设我们需要检查某个特定的元素是否存在
                # success_element = soup.find('div', {'class': 'success-message'})
                # assume(success_element is not None)

                logging.info('所有断言执行完毕，汇总结果')

        except requests.exceptions.RequestException as e:
            logging.error(f"API请求失败: {str(e)}")
            pytest.fail(f"API请求失败: {str(e)}")
        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            pytest.fail(f"测试用例执行失败: {str(e)}")
        finally:
            if ak:
                ak.close_session()