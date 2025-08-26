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

# 导入自定义模块
from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import *
from api_key.apikey import ApiKey


@allure.epic("添加客户-添加供应商-添加商品")
class TestTree:
    # 类变量
    ke_hu_bian_ma = None
    zhong_wen_qch = None

    TEMP_TABLES = {
        "cus": "md_cus_back",  # 客户表备份
        "sup": "md_sup_back",  # 供应商表备份
        "goods": "md_goods_back"  # 商品表备份
    }

    def setup_method(self):
        """测试方法执行前准备"""
        logging.info('===== 测试准备开始 =====')
        try:
            self.db = PyMySql()
            self.fk = Faker(locale='zh_CN')

            # 备份三张表的原始数据
            for table, temp_table in self.TEMP_TABLES.items():
                try:
                    # 1. 删旧临时表
                    drop_sql = f"DROP TABLE IF EXISTS {temp_table};"
                    self.db.exec(drop_sql)

                    # 2. 新建临时表备份数据
                    backup_sql = f"CREATE TABLE {temp_table} AS SELECT * FROM md_{table};"
                    self.db.exec(backup_sql)
                    logging.info(f"成功备份 {table} 表数据到 {temp_table}")
                except Exception as e:
                    logging.error(f"备份 {table} 表失败: {str(e)}")
                    raise
        except Exception as e:
            logging.error(f"测试准备失败: {str(e)}")
            if hasattr(self, 'db'):
                self.db.close()
            raise

    def teardown_method(self):
        """测试方法执行后清理"""
        logging.info('===== 测试清理开始 =====')
        if not hasattr(self, 'db'):
            logging.warning("数据库连接不存在，跳过清理")
            return

        try:
            try:
                # 1. 清空当前表数据
                for table in ["md_cus", "md_sup", "md_goods"]:
                    try:
                        truncate_sql = f"TRUNCATE TABLE {table};"
                        self.db.exec(truncate_sql)
                        logging.info(f"成功清空表 {table} 数据")
                    except Exception as e:
                        logging.error(f"清空表 {table} 失败: {str(e)}")

                # 2. 从临时表还原数据
                for table, temp_table in self.TEMP_TABLES.items():
                    try:
                        restore_sql = f"INSERT INTO md_{table} SELECT * FROM {temp_table};"
                        self.db.exec(restore_sql)
                        logging.info(f"成功从 {temp_table} 还原 {table} 表数据")
                    except Exception as e:
                        logging.error(f"还原 {table} 表数据失败: {str(e)}")

                # 3. 删除临时表
                for temp_table in self.TEMP_TABLES.values():
                    try:
                        drop_sql = f"DROP TABLE IF EXISTS {temp_table};"
                        self.db.exec(drop_sql)
                        logging.info(f"成功删除临时表 {temp_table}")
                    except Exception as e:
                        logging.error(f"删除临时表 {temp_table} 失败: {str(e)}")

            except Exception as e:
                logging.error(f"数据清理过程中发生错误: {str(e)}")
                self.db.rollback()
                raise
            finally:
                self.db.close()
                logging.info('数据库连接已关闭')
        except Exception as e:
            logging.error(f"测试清理阶段发生严重错误: {str(e)}")
            raise

    @allure.feature("01.基本资料")
    @allure.story("01.添加客户")
    @pytest.mark.add_basic_data
    @pytest.mark.wms_all
    def test__addcustomer(self):
        """测试添加客户功能"""
        ak = None
        try:
            ak = ApiKey()
            url = '/jeewms/mdCusController.do'

            # 生成测试数据
            bianma = self.fk.random_number(digits=5)
            company = self.fk.company()
            address = self.fk.address()
            name = self.fk.name()
            mobile = self.fk.phone_number()

            data = {
                "doAdd": "",
                "xingYeFenLei": "QY_SX_001",
                "keHuBianMa": bianma,
                "keHuShuXing": "10",
                "keHuZhuangTai": "10",
                "zhongWenQch": company,
                "diZhi": address,
                "zhuLianXiRen": name,
                "shouJi": mobile
            }

            # 发送请求
            try:
                res = ak.http(case_method='post', test_url=url, data=data)
                res.raise_for_status()  # 检查HTTP请求是否成功
            except Exception as e:
                logging.error(f"API请求失败: {str(e)}")
                raise

            # 验证响应
            with allure.step("验证接口响应"):
                info = res.text
                logging.info(f"添加客户响应: {info}")

                try:
                    assume('客户添加成功' in info, '断言添加失败')
                except Exception as e:
                    logging.error(f"响应断言失败: {str(e)}")
                    raise

            # 验证数据库
            with allure.step("验证数据库记录"):
                try:
                    # 查询客户编码
                    ke_hu_bian_ma = self.db.executeall(
                        f"SELECT ke_hu_bian_ma FROM md_cus WHERE zhu_lian_xi_ren = '{data['zhuLianXiRen']}'")

                    if not ke_hu_bian_ma:
                        raise AssertionError("未找到对应的客户编码")

                    TestTree.ke_hu_bian_ma = ke_hu_bian_ma[0][0]
                    logging.info(f'客户编码验证通过: {TestTree.ke_hu_bian_ma}')
                    assume(str(data['keHuBianMa']) in str(ke_hu_bian_ma[0][0]), '客户编码不匹配')

                    # 查询企业名称
                    zhong_wen_qch = self.db.executeall(
                        f"SELECT zhong_wen_qch FROM md_cus WHERE ke_hu_bian_ma = '{ke_hu_bian_ma[0][0]}'")

                    if not zhong_wen_qch:
                        raise AssertionError("未找到对应的企业名称")

                    TestTree.zhong_wen_qch = zhong_wen_qch[0][0]
                    logging.info(f'企业名称验证通过: {TestTree.zhong_wen_qch}')
                    assume(str(data['zhongWenQch']) in str(zhong_wen_qch[0][0]), '企业名称不匹配')

                except Exception as e:
                    logging.error(f"数据库验证失败: {str(e)}")
                    raise

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            pytest.fail(f"测试失败: {str(e)}")
        finally:
            if ak:
                ak.close_session()

    @allure.feature("01.基本资料")
    @allure.story("02.添加供应商")
    @pytest.mark.add_basic_data
    @pytest.mark.wms_all
    def test_addprovider(self):
        """测试添加供应商功能"""
        ak = None
        try:
            if not TestTree.zhong_wen_qch:
                raise ValueError("缺少必要的测试数据: 客户企业名称")

            ak = ApiKey()
            url = '/jeewms/mdSupController.do'

            # 生成测试数据
            bianma = self.fk.random_number(digits=5)
            address = self.fk.address()
            name = self.fk.name()
            mobile = self.fk.phone_number()

            data = {
                "doAdd": "",
                "id": "",
                "xingYeFenLei": "QY_SX_001",
                "gysBianMa": bianma,
                "zhongWenQch": TestTree.zhong_wen_qch,
                "diZhi": address,
                "zhuLianXiRen": name,
                "dianHua": "",
                "shouji": mobile,
                "emaildiZhi": "",
                "beiZhu": ""
            }

            # 发送请求
            try:
                res = ak.http(case_method='post', test_url=url, data=data)
                res.raise_for_status()
            except Exception as e:
                logging.error(f"API请求失败: {str(e)}")
                raise

            # 验证响应
            with allure.step("验证接口响应"):
                info = res.text
                logging.info(f"添加供应商响应: {info}")

                try:
                    assume('供应商添加成功' in info, '断言添加失败')
                except Exception as e:
                    logging.error(f"响应断言失败: {str(e)}")
                    raise

            # 验证数据库
            with allure.step("验证数据库记录"):
                try:
                    # 查询供应商企业名称
                    providerqch = self.db.executeall(
                        f"SELECT zhong_wen_qch FROM md_sup WHERE gys_bian_ma = '{data['gysBianMa']}'")

                    if not providerqch:
                        raise AssertionError("未找到对应的供应商记录")

                    logging.info(f'供应商企业名称验证通过: {providerqch[0][0]}')
                    assume(str(data['zhongWenQch']) in str(providerqch[0][0]), '企业名称不匹配')

                    # 查询联系人
                    xiren = self.db.executeall(
                        f"SELECT zhu_lian_xi_ren FROM md_sup WHERE zhong_wen_qch = '{providerqch[0][0]}'")

                    if not xiren:
                        raise AssertionError("未找到对应的联系人")

                    logging.info(f'联系人验证通过: {xiren[0][0]}')
                    assume(str(data['zhuLianXiRen']) in str(xiren[0][0]), '联系人不匹配')

                except Exception as e:
                    logging.error(f"数据库验证失败: {str(e)}")
                    raise

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            pytest.fail(f"测试失败: {str(e)}")
        finally:
            if ak:
                ak.close_session()

    @allure.feature("01.基本资料")
    @allure.story("03.添加商品")
    @pytest.mark.add_basic_data
    @pytest.mark.wms_all
    def test_addgoods(self):
        """测试添加商品功能"""
        ak = None
        try:
            if not TestTree.ke_hu_bian_ma:
                raise ValueError("缺少必要的测试数据: 客户编码")

            ak = ApiKey()
            url = '/jeewms/mdGoodsController.do'

            # 生成测试数据
            bianma = self.fk.random_number(digits=5)
            price = self.fk.random_int(min=10, max=100)
            num = self.fk.random_number(digits=1)
            word = self.fk.word()

            data = {
                "doAdd": "",
                "id": "",
                "suoShuKeHu": TestTree.ke_hu_bian_ma,
                "cfWenCeng": "常温",
                "chpShuXing": "整体计重",
                "gaoDanPin": price,
                "shpBianMa": bianma,
                "shpMingCheng": f"{num}{word}橘子",
                "shlDanWei": "箱",
                "jfShpLei": "10",
                "chlKongZhi": "N",
                "chlShl": "1",
                "minStock": "400"
            }

            # 发送请求
            try:
                res = ak.http(case_method='post', test_url=url, data=data)
                res.raise_for_status()
            except Exception as e:
                logging.error(f"API请求失败: {str(e)}")
                raise

            # 验证响应
            with allure.step("验证接口响应"):
                info = res.text
                logging.info(f"添加商品响应: {info}")
                print(info)

                try:
                    assume('商品信息添加成功' in info, '断言添加失败')
                except Exception as e:
                    logging.error(f"响应断言失败: {str(e)}")
                    raise

            # 验证数据库
            with allure.step("验证数据库记录"):
                try:
                    # 查询商品价格
                    price_result = self.db.executeall(
                        f"SELECT gao_dan_pin FROM md_goods WHERE shp_ming_cheng = '{data['shpMingCheng']}'")

                    if not price_result:
                        raise AssertionError("未找到对应的商品记录")

                    logging.info(f'商品价格验证通过: {price_result[0][0]}')
                    assume(str(data['gaoDanPin']) in str(price_result[0][0]), '价格不匹配')

                    # 查询所属客户
                    kehu_result = self.db.executeall(
                        f"SELECT suo_shu_ke_hu FROM md_goods WHERE gao_dan_pin = '{price_result[0][0]}'")

                    if not kehu_result:
                        raise AssertionError("未找到对应的客户信息")

                    logging.info(f'所属客户验证通过: {kehu_result[0][0]}')
                    assume(str(data['suoShuKeHu']) in str(kehu_result[0][0]), '客户不匹配')

                except Exception as e:
                    logging.error(f"数据库验证失败: {str(e)}")
                    raise

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            pytest.fail(f"测试失败: {str(e)}")
        finally:
            if ak:
                ak.close_session()