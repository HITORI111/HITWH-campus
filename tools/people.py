"""Build the original modular wardrobe, independently from the map bake."""
from students.distance import Wardrobe
from students import common,clothes,face,hair,accessories,audience
def build():
    r=common.skeleton()
    book=Wardrobe()
    for module in [face,hair,clothes,accessories]:module.build(book,r)
    book.save()
    audience.build()
if __name__=='__main__':build()
