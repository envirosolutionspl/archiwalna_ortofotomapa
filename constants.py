FEED_URL = 'https://qgisfeed.envirosolutions.pl/'
INDUSTRIES_URL = 'https://qgisfeed.envirosolutions.pl/api/v1/industries/'
INDUSTRIES_TIMEOUT_MS = 3000

# Klucze QgsSettings wspólne dla wszystkich
# wtyczek EnviroSolutions w profilu QGIS
FEED_KEY_USER_ID = 'anonymous_user_id'
FEED_KEY_INDUSTRY = 'selected_industry'
FEED_APP_PROPERTY_DIALOG_HANDLED = 'envirosolutions_industry_dialog_handled'


OLDEST_ORTO_YEAR = 1957

QT_VER = {
    6: "6."
}

ORTO_SERVICE_URL = (
    "https://mapy.geoportal.gov.pl/wss/service/"
    "PZGIK/ORTO/WMS/StandardResolutionTime"
    )
WMS_BASE_PARAMS = (
    "IgnoreGetFeatureInfoUrl=1&IgnoreGetMapUrl=1&contextualWMSLegend=0"
    "&crs=EPSG:2180&format=image/jpeg&layers=Raster&styles=&url="
    )
WMS_TIME_SUFFIX = "-01-01T00%3A00%3A00.000%2B01%3A00"

INITIAL_SCALE = 37147

HOME_LINK = 'https://envirosolutions.pl/wtyczki-qgis/archiwalna-ortofotomapa/'

FOOTER_LINK_COLORS = {'light': '#4a5250', 'dark': '#b8c0bc'}

FOOTER_LOGOS = {'light': 'es_logo_h.png', 'dark': 'ESENG_poz_white.png'}

THEME_ICONS = {
    'btn_help': 'help_primary.svg',
    'btn_first': 'skip_first_primary_text.svg',
    'btn_prev': 'chevron_left_primary_text.svg',
    'btn_next': 'chevron_right_primary_text.svg',
    'btn_last': 'skip_last_primary_text.svg',
    'btn_close': 'close.svg'
}
