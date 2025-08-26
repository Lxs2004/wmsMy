import allure
import pytest
import os
import sys
import logging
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
        logging.info('测试执行前 - 开始初始化')
        try:
            self.db = PyMySql()
            # 创建备份表
            self.db.executeall(f'CREATE TABLE IF NOT EXISTS md_goods2 SELECT * FROM md_goods')
            self.db.executeall(f'CREATE TABLE IF NOT EXISTS wm_im_notice_h2 SELECT * FROM wm_im_notice_h')
            self.db.executeall(f'CREATE TABLE IF NOT EXISTS wm_im_notice_i2 SELECT * FROM wm_im_notice_i')
            logging.info('测试执行前 - 初始化完成')
        except Exception as e:
            logging.error(f'测试初始化失败: {str(e)}')
            if hasattr(self, 'db'):
                self.db.close()
            raise

    def teardown_method(self):
        logging.info('测试执行后 - 开始清理')
        try:
            if hasattr(self, 'db'):
                try:
                    # 恢复数据
                    self.db.executeall(f'TRUNCATE TABLE md_goods')
                    self.db.executeall(f'TRUNCATE TABLE wm_im_notice_h')
                    self.db.executeall(f'TRUNCATE TABLE wm_im_notice_i')

                    self.db.executeall(f'INSERT INTO md_goods SELECT * FROM md_goods2')
                    self.db.executeall(f'INSERT INTO wm_im_notice_h SELECT * FROM wm_im_notice_h2')
                    self.db.executeall(f'INSERT INTO wm_im_notice_i SELECT * FROM wm_im_notice_i2')

                    # 删除备份表
                    self.db.executeall(f'DROP TABLE IF EXISTS md_goods2')
                    self.db.executeall(f'DROP TABLE IF EXISTS wm_im_notice_h2')
                    self.db.executeall(f'DROP TABLE IF EXISTS wm_im_notice_i2')

                    self.db.close()
                    logging.info('测试执行后 - 数据恢复完成')
                except Exception as e:
                    logging.error(f'测试清理过程中发生错误: {str(e)}')
                    self.db.close()
                    raise
        except Exception as e:
            logging.error(f'测试清理失败: {str(e)}')
            raise

    shpmingcheng = None
    shpbianma = None

    @allure.feature("添加商品")
    @pytest.mark.addwms
    @pytest.mark.wms_all
    def test_mdGoodsController(self):
        ak = None
        try:
            # 初始化工具类
            ak = ApiKey()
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

            with allure.step("接口返回信息校验及打印"):
                logging.info("添加商品")
                info = res.json()
                msg = info.get('msg', '无返回消息')
                logging.info(f"接口返回: {info}")

                # 查询数据库
                sjk = self.db.executeall(f'SELECT shp_ming_cheng FROM md_goods WHERE shp_ming_cheng="小瓜"')
                sjk2 = self.db.executeall(f'SELECT shp_bian_ma FROM md_goods WHERE shp_ming_cheng="小瓜"')

                if not sjk or not sjk2:
                    raise AssertionError("数据库中未找到添加的商品")

                TestTree.shpmingcheng = sjk[0][0]
                TestTree.shpbianma = sjk2[0][0]

                # 断言
                assume('添加成功' in msg)
                assume('小瓜' in TestTree.shpmingcheng)

                logging.info('所有断言执行完毕，汇总结果')

        except Exception as e:
            logging.error(f'测试用例执行失败: {str(e)}')
            if ak:
                # 可以在这里添加错误截图或更多诊断信息
                pass
            raise

    imcardri = None
    spid = None
    spnotice = None

    @allure.feature("其他入库")
    @pytest.mark.addwms
    @pytest.mark.wms_all
    def test_wmImNotice(self):
        ak = None
        try:


            ak = ApiKey()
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

            with allure.step("接口返回信息校验及打印"):
                logging.info("其他入库")
                info = res.json()
                msg = info.get('msg', '无返回消息')
                logging.info(f"接口返回: {info}")

                # 这里可以添加更多断言
                # 例如检查返回状态码或特定字段

        except Exception as e:
            logging.error(f'测试用例执行失败: {str(e)}')
            if ak:
                # 可以在这里添加错误截图或更多诊断信息
                pass
            raise

    goodsname = None

    @allure.feature("批量收货")
    @pytest.mark.addwms
    @pytest.mark.wms_all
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