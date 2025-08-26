import allure
import pytest
import os
import sys
import logging
from pytest_assume.plugin import assume
from faker import Faker

# 获取项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import setup_logger
from api_key.apikey import ApiKey

# 初始化日志
logg, log_file = setup_logger()


@allure.epic("接口测试")
class TestTree:
    @classmethod
    def setup_class(cls):
        """类级别初始化"""
        try:
            cls.db = PyMySql()
            cls.fk = Faker("zh_CN")
            logging.info("===== 测试类初始化开始 =====")

            # 备份表（如果不存在则创建）
            cls.db.exec("DROP TABLE IF EXISTS md_cus_back")
            cls.db.exec("DROP TABLE IF EXISTS md_goods_back")
            cls.db.exec("DROP TABLE IF EXISTS wm_im_notice_h_back")
            cls.db.exec("DROP TABLE IF EXISTS wm_im_notice_i_back")

            cls.db.executeall("CREATE TABLE md_cus_back AS SELECT * FROM md_cus")
            cls.db.executeall("CREATE TABLE md_goods_back AS SELECT * FROM md_goods")
            cls.db.executeall("CREATE TABLE wm_im_notice_h_back AS SELECT * FROM wm_im_notice_h")
            cls.db.executeall("CREATE TABLE wm_im_notice_i_back AS SELECT * FROM wm_im_notice_i")

        except Exception as e:
            logging.error(f"初始化失败: {str(e)}")
            raise  # 重新抛出异常，让 pytest 标记为失败

    @classmethod
    def teardown_class(cls):
        """类级清理"""
        try:
            logging.info("===== 测试类清理开始 =====")

            # 恢复表数据
            cls.db.executeall("TRUNCATE TABLE md_cus")
            cls.db.executeall("TRUNCATE TABLE md_goods")
            cls.db.executeall("TRUNCATE TABLE wm_im_notice_h")
            cls.db.executeall("TRUNCATE TABLE wm_im_notice_i")

            cls.db.exec("INSERT INTO md_cus SELECT * FROM md_cus_back")
            cls.db.exec("INSERT INTO md_goods SELECT * FROM md_goods_back")
            cls.db.exec("INSERT INTO wm_im_notice_h SELECT * FROM wm_im_notice_h_back")
            cls.db.exec("INSERT INTO wm_im_notice_i SELECT * FROM wm_im_notice_i_back")

            # 删除备份表
            cls.db.exec("DROP TABLE md_cus_back")
            cls.db.exec("DROP TABLE md_goods_back")
            cls.db.exec("DROP TABLE wm_im_notice_h_back")
            cls.db.exec("DROP TABLE wm_im_notice_i_back")

            cls.db.close()
            logging.info("===== 测试类清理完成 =====")

        except Exception as e:
            logging.error(f"清理失败: {str(e)}")
            raise

    # 共享变量
    keHuBianMa = None
    zhongWenQch = None
    shpBianMa = None
    shpMingCheng = None
    shlDanWei = None

    @allure.feature("01添加用户")
    @allure.story("02.一般场景")
    @pytest.mark.return_shipping
    @pytest.mark.order(1)
    @pytest.mark.wms_all
    def test_login(self):
        """测试添加用户"""
        try:
            ak = ApiKey()
            url = '/jeewms/mdCusController.do?doAdd'

            # 生成测试数据
            keHuBianMa = self.fk.name()
            datainfo = {
                'xingYeFenLei': self.fk.numerify(text='#' * 5),
                'keHuBianMa': keHuBianMa,
                'keHuShuXing': self.fk.numerify(text='#' * 5),
                'keHuZhuangTai': self.fk.numerify(text='#' * 5),
                'zhongWenQch': keHuBianMa
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=datainfo)
            info = res.text
            logging.info(f"接口响应: {info}")

            # 验证响应
            msg = ak.get_value(info, 'msg')
            assume(msg == '客户添加成功', f"预期 '客户添加成功', 实际 '{msg}'")

            # 验证数据库
            dy = self.db.executeall(f'SELECT ke_hu_bian_ma FROM md_cus WHERE ke_hu_bian_ma = "{keHuBianMa}"')
            assume(dy and dy[0][0] == keHuBianMa, f"数据库验证失败: {dy}")

            # 保存数据供后续测试使用
            TestTree.keHuBianMa = keHuBianMa
            TestTree.zhongWenQch = keHuBianMa

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise  # 重新抛出异常，让 pytest 记录失败

    @allure.feature("01添加商品")
    @allure.story("02.一般场景")
    @pytest.mark.return_shipping
    @pytest.mark.order(2)
    @pytest.mark.wms_all
    def test_addgoods(self):
        """测试添加商品"""
        try:
            if not TestTree.keHuBianMa:
                pytest.fail("前置条件失败: 客户编码未生成")

            ak = ApiKey()
            url = '/jeewms/mdGoodsController.do?doAdd'

            # 生成测试数据
            shpMingCheng = self.fk.name()
            datainfo = {
                'suoShuKeHu': f'{TestTree.keHuBianMa}-{TestTree.zhongWenQch}',
                'cfWenCeng': '恒温',
                'chpShuXing': '日用',
                'gaoDanPin': 12,
                'shpBianMa': '999999',
                'shpMingCheng': shpMingCheng,
                'shlDanWei': '个'
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=datainfo)
            info = res.text
            logging.info(f"接口响应: {info}")

            # 验证响应
            msg = ak.get_value(info, 'msg')
            assume(msg == '商品信息添加成功', f"预期 '商品信息添加成功', 实际 '{msg}'")

            # 验证数据库
            dy = self.db.exec(f'SELECT shp_bian_ma FROM md_goods WHERE shp_ming_cheng = "{shpMingCheng}"')
            assume(dy, f"数据库查询无结果: {shpMingCheng}")

            # 保存数据供后续测试使用
            TestTree.shpBianMa = datainfo['shpBianMa']
            TestTree.shpMingCheng = shpMingCheng
            TestTree.shlDanWei = datainfo['shlDanWei']

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise

    @allure.feature("01进货")
    @allure.story("02.一般场景")
    @pytest.mark.return_shipping
    @pytest.mark.order(3)
    @pytest.mark.wms_all
    def test_wmImNotice(self):
        """测试进货通知"""
        try:
            if not all([TestTree.keHuBianMa, TestTree.shpBianMa]):
                pytest.fail("前置条件失败: 客户或商品未生成")

            ak = ApiKey()
            url = '/jeewms/wmImNoticeHController.do?doAdd'

            # 生成测试数据
            datainfo = {
                'cusCode': TestTree.keHuBianMa,
                'imData': '2025-07-03 18:58:11',
                'imCusCode': '666388821121',
                'imCarNo': '23786764312121',
                'imCarDri': '京东集团有限公司',
                'supName': '蜜雪冰城',
                'areaCode': 'A库区',
                'storeCode': '02',
                'imBeizhu': '123456',
                'wmImNoticeIList[0].goodsCode': f'{TestTree.shpBianMa}-{TestTree.shpMingCheng}-{TestTree.shlDanWei}',
                'wmImNoticeIList[0].goodsCount': 1,
                'wmImNoticeIList[0].binPre': 'I'
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=datainfo)
            info = res.text
            logging.info(f"接口响应: {info}")

            # 验证响应
            msg = ak.get_value(info, 'msg')
            assume(msg == '进货通知添加成功', f"预期 '进货通知添加成功', 实际 '{msg}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise

    @allure.feature("01退货")
    @allure.story("02.一般场景")
    @pytest.mark.return_shipping
    @pytest.mark.order(4)
    @pytest.mark.wms_all
    def test_wmImNoticeshipping(self):
        """测试退货通知"""
        try:
            if not all([TestTree.keHuBianMa, TestTree.shpBianMa]):
                pytest.fail("前置条件失败: 客户或商品未生成")

            ak = ApiKey()
            url = '/jeewms/wmImNoticeHController.do?doAdd'

            # 生成测试数据
            datainfo = {
                'cusCode': TestTree.keHuBianMa,
                'imData': '2025-07-03 18:58:11',
                'imCusCode': '666388821121',
                'imCarNo': '23786764312121',
                'imCarDri': '京东集团有限公司',
                'supName': '蜜雪冰城',
                'areaCode': 'A库区',
                'storeCode': '02',
                'imBeizhu': '123456',
                'wmImNoticeIList[0].goodsCode': f'{TestTree.shpBianMa}-{TestTree.shpMingCheng}-{TestTree.shlDanWei}',
                'wmImNoticeIList[0].goodsCount': 1,
                'wmImNoticeIList[0].binPre': 'N'  # 退货标记
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=datainfo)
            info = res.text
            logging.info(f"接口响应: {info}")

            # 验证响应
            msg = ak.get_value(info, 'msg')
            assume('成功' in msg, f"预期包含 '成功', 实际 '{msg}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise