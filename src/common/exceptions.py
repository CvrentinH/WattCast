class PipelineError(Exception):
    pass


class StorageError(Exception):
    pass


class BucketInitError(Exception):
    pass


class FetchError(Exception):
    pass


class DBInitError(Exception):
    pass


class DBSessionError(Exception):
    pass


class DBMigrateError(Exception):
    pass
