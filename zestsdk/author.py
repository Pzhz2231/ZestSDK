"""Optional Python authoring API. Only the generated data goes to the host."""
from copy import deepcopy
from pathlib import Path
from .contract import build, canonical, validate, HOST
from .modules import caps


class Plugin:
    def __init__(self, id, version, name, summary, *, license="LicenseRef-Private", offline=False):
        publisher, slug = id.split("/")
        self.data = {
            "manifest": dict(schemaVersion=2, publisherId=publisher, pluginId=slug, name=name,
                             summary=summary, version=version, license=license, dependencies={},
                             hostApiRange=[HOST, "2.0.0"], requiredCapabilities=[],
                             offlinePolicy="required" if offline else "edit-only"),
            "provides": {}, "slots": {}, "contributes": []
        }

    def requires(self, plugin, minimum, before):
        self.data["manifest"]["dependencies"][plugin] = [minimum, before]
        return self

    def provide(self, id, args, returns, body):
        if id in self.data["provides"]:
            raise ValueError("Duplicate function ID")
        self.data["provides"][id] = dict(args=[dict(id=k, type=v) for k,v in args.items()],
                                        returns=returns, body=body)
        return self

    def slot(self, id, port, title, outputs):
        if id in self.data["slots"]:
            raise ValueError("Duplicate slot ID")
        self.data["slots"][id] = dict(port=port, title=title, outputs=outputs)
        return self

    def add(self, id, port, title, body, *, fields=None, via=None):
        entry = dict(id=id, port=port, title=title, fields=fields or {}, body=body)
        if via is not None:
            entry["via"] = via
        self.data["contributes"].append(entry)
        return self

    def source(self):
        doc = deepcopy(self.data)
        doc["manifest"]["requiredCapabilities"] = caps(doc)
        validate(doc)
        return doc

    def write(self, path):
        pkg = build(self.source())
        with Path(path).open("xb") as stream:
            stream.write(canonical(pkg) + b"\n")
        return pkg
