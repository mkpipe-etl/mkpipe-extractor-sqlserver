from urllib.parse import unquote

from mkpipe.spark import JdbcExtractor

JAR_PACKAGES = ['com.microsoft.sqlserver:mssql-jdbc:12.8.1.jre11']


class SqlserverExtractor(JdbcExtractor, variant='sqlserver'):
    driver_name = 'sqlserver'
    driver_jdbc = 'com.microsoft.sqlserver.jdbc.SQLServerDriver'

    def _tz_schema_clause(self, table):
        name = table.name.strip()
        if '.' in name:
            schema_part, _, table_part = name.rpartition('.')
            return (
                f'table_schema = {self._quote_literal(schema_part)} '
                f'AND table_name = {self._quote_literal(table_part)}'
            )
        return (
            f'table_schema = SCHEMA_NAME() '
            f'AND table_name = {self._quote_literal(name)}'
        )

    def _tz_type_aware(self, data_type):
        return 'datetimeoffset' in str(data_type).strip().lower()

    def build_jdbc_url(self):
        password = unquote(self.password)
        return (
            f'jdbc:{self.driver_name}://{self.host}:{self.port}'
            f';databaseName={self.database}'
            f';user={self.username}'
            f';password={password}'
            f';encrypt=false;trustServerCertificate=false'
        )
