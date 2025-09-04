from pydantic import BaseModel


def process(string: str):
    return "".join(ch for ch in string if ch.isalnum())

class OrgResponse(BaseModel):
    id: str
    inn: str
    name: str
    shortName: str

    def __eq__(self, other):
        attrlist = ["inn", "name", "shortName"]
        for attr in attrlist:
            self_value = getattr(self, attr)
            other_value = getattr(other, attr)
            if not process(self_value) == process(other_value):
                return False

        return True