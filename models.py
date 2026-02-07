from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    brand_description = Column(Text)
    tone = Column(String)
    goal = Column(String)

    posts = relationship("GeneratedPost", back_populates="project")


class GeneratedPost(Base):
    __tablename__ = "generated_posts"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    topic = Column(String)
    post_type = Column(String)
    content = Column(Text)

    project = relationship("Project", back_populates="posts")
