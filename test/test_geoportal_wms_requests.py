import unittest
import sys
import os
import importlib
from unittest.mock import MagicMock
from .constants import YEARS, NETWORK_TIMEOUT_MS
from qgis.PyQt.QtCore import QObject
from qgis.PyQt.QtNetwork import QNetworkRequest
from qgis.core import (
    QgsApplication,
    QgsRasterLayer,
    QgsNetworkAccessManager
)

# Dynamiczna sciezka i konfiguracja nazwy pakietu
current_dir = os.path.dirname(os.path.abspath(__file__))
plugin_dir = os.path.dirname(current_dir)
plugins_dir = os.path.dirname(plugin_dir)
sys.path.insert(0, plugins_dir)

# nazwa folderu wtyczki
plugin_package_name = os.path.basename(plugin_dir)


class NetworkLogger(QObject):
    def __init__(self):
        super().__init__()
        self.reset()

    def reset(self):
        self.last_status = None
        self.last_error = None
        self.last_error_str = ""
        self.timed_out = False
        self.last_url = "Nieznany URL"
        self.reply_received = False

    def on_finished(self, reply):
        attr = QNetworkRequest.Attribute.HttpStatusCodeAttribute

        self.last_status = reply.attribute(attr)
        self.last_error = reply.error()
        self.last_error_str = reply.errorString()
        self.reply_received = True

    def on_timeout(self, *args):
        self.timed_out = True


class TestGeoportalFutureProof(unittest.TestCase):

    qgs = None
    nam = None
    logger = None
    test_results = []
    plugin = None
    _default_timeout = None  # Domyślny timeout QGIS

    @classmethod
    def setUpClass(cls):
        if QgsApplication.instance() is None:
            cls.qgs = QgsApplication([], False)
            cls.qgs.initQgis()
        else:
            cls.qgs = QgsApplication.instance()

        cls._default_timeout = QgsNetworkAccessManager.timeout()
        QgsNetworkAccessManager.setTimeout(NETWORK_TIMEOUT_MS)

        cls.nam = QgsNetworkAccessManager.instance()
        cls.logger = NetworkLogger()
        cls.nam.finished.connect(cls.logger.on_finished)
        cls.nam.requestTimedOut.connect(cls.logger.on_timeout)

        cls.test_results = []

        # Importowanie modulu wtyczki
        module_name = f"{plugin_package_name}.archiwalna_ortofotomapa"
        plugin_module = importlib.import_module(module_name)
        cls.ArchiwalnaOrtofotomapa = plugin_module.ArchiwalnaOrtofotomapa

        # Inicjalizacja wtyczki w trybie testowym
        # (bez UI i ciezkich zaleznosci)
        cls.iface_mock = MagicMock()
        cls.plugin = cls.ArchiwalnaOrtofotomapa(cls.iface_mock, is_tested=True)

    @classmethod
    def tearDownClass(cls):
        print("\n" + "="*60)
        print(f"RAPORT PODSUMOWUJĄCY ({len(cls.test_results)} przypadków)")
        print("="*60)

        passed = [r for r in cls.test_results if r['status'] == 'OK']
        failed = [r for r in cls.test_results if r['status'] != 'OK']

        print(f"SUKCES: {len(passed)}")
        print(f"BŁĄD:   {len(failed)}")

        if failed:
            print("-" * 60)
            print("Szczegóły błędów:")
            for item in failed:
                print(f" -> Rok {item['year']}: {item['reason']}")
        print("="*60 + "\n")

        if cls._default_timeout is not None:
            QgsNetworkAccessManager.setTimeout(cls._default_timeout)

        if cls.qgs:
            cls.qgs.exitQgis()
            cls.qgs = None

    def testYearsAvailability(self):

        for year in YEARS:
            with self.subTest(year=year):
                self.logger.reset()

                uri = self.plugin.makeDataSourceUri(year)

                layer = QgsRasterLayer(uri, f"orto_{year}", "wms")

                status = self.logger.last_status
                result_entry = {'year': year, 'status': 'FAIL', 'reason': ''}

                if not self.logger.reply_received:
                    result_entry['reason'] = "Brak odpowiedzi od GUGiK."
                elif self.logger.timed_out:
                    result_entry['reason'] = (
                        f"Przekroczono timeout: {NETWORK_TIMEOUT_MS} ms."
                    )
                elif status is None:
                    result_entry['reason'] = (
                        f"Błąd sieci: {self.logger.last_error_str}"
                    )
                elif status != 200:
                    result_entry['reason'] = f"Kod HTTP {status}"
                elif not layer.isValid():
                    result_entry['reason'] = (
                        f"HTTP 200, ale warstwa Invalid: "
                        f"{layer.error().message()}"
                    )
                else:
                    result_entry['status'] = 'OK'
                    result_entry['reason'] = "OK"

                self.test_results.append(result_entry)

                self.assertEqual(
                    result_entry['status'],
                    'OK',
                    f"Rok {year}: {result_entry['reason']}"
                )

                # Warstwa sprzatajaca by uniknac bledu typu QWaitCondition
                del layer


if __name__ == "__main__":
    unittest.main()
