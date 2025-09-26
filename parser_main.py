# -*- coding: utf-8 -*-

import urllib
from urllib import request
from typing import List
from datetime import datetime
import sqlite3


class PostUnit:
    def __init__(self):
        self.id = None
        self.date: str = "01.01.1970"
        self.count_of_likes: int = 0
        self.count_of_reposts: int = 0
        self.text: str = ""

ADDRESS_OF_NEWS_COMMUNITY = "https://vk.com/novosti_moscow_vk"

REQUEST_FOR_10_NEWS_ITEMS = "https://vk.com/al_wall.php?act=get_wall&al=1&fixed=&offset=5&onlyCache=false&owner_id=-166856580&type=own&wall_start_from="

DELIMETER_1 = "&quot;text&quot;:&quot;"
DELIMETER_2 = "\"text\":\""

CAROUSEL_RATIO_TECH_ATTR_1 = "&quot;carousel_ratio&quot;:"
CAROUSEL_RATIO_TECH_ATTR_2 = "\"carousel_ratio\":"

DATE_TECH_ATTR_1 = "&quot;date&quot;:"
DATE_TECH_ATTR_2 = "\"date\":"

ID_TECH_ATTR_1 = "&quot;id&quot;:"
ID_TECH_ATTR_2 = "\"id\":"

LIKES_TECH_ATTR_1 = "&quot;likes&quot;:"
LIKES_TECH_ATTR_2 = "\"likes\":"

REPOSTS_TECH_ATTR_1 = "&quot;reposts&quot;:"
REPOSTS_TECH_ATTR_2 = "\"reposts\":"

TEXT_TECH_ATTR_1 = "&quot;text&quot;:"
TEXT_TECH_ATTR_2 = "\"text\":"

COUNT_TECH_ATTR_1 = "&quot;count&quot;:"
COUNT_TECH_ATTR_2 = "\"count:\""

HTML_TAG_DIV_POST_CONTENT_1 = "<div class=\"PostContentContainer__root PostContentContainer\""
HTML_TAG_DIV_POST_CONTENT_2 = "<div class=\\\"PostContentContainer__root PostContentContainer\\\""
HTML_ATTR_DATA_EXEC = "data-exec"
HTML_QUOT = "&quot;"
HTML_TAG_LINE_BREAK = "&lt;br&gt;&lt;br&gt;"

LENGTH_OF_HTML_TAG_DIV_POST_CONTENT_1 = len(HTML_TAG_DIV_POST_CONTENT_1)
LENGTH_OF_HTML_TAG_DIV_POST_CONTENT_2 = len(HTML_TAG_DIV_POST_CONTENT_2)


def deserialize_response_in_list_of_post_content_container(resp: str, list_of_post_content_containers: List[str]) -> None:
    tag_index = 0
    last_found_index = 0
    while True:
        tag_index = resp.find(HTML_TAG_DIV_POST_CONTENT_1, last_found_index + LENGTH_OF_HTML_TAG_DIV_POST_CONTENT_1)
        temp_length_of_tag = LENGTH_OF_HTML_TAG_DIV_POST_CONTENT_1
        if tag_index >= 0:
            last_found_index = tag_index
        else:
            tag_index = resp.find(HTML_TAG_DIV_POST_CONTENT_2, last_found_index + LENGTH_OF_HTML_TAG_DIV_POST_CONTENT_2)
            temp_length_of_tag = LENGTH_OF_HTML_TAG_DIV_POST_CONTENT_2
            if tag_index >= 0:
                last_found_index = tag_index
            else:
                break
        attr_index = resp.find(HTML_ATTR_DATA_EXEC, tag_index + temp_length_of_tag)
        revers_angle_bracket_index = resp.find( ">", tag_index + temp_length_of_tag)
        list_of_post_content_containers.append(resp[attr_index:revers_angle_bracket_index])


def deserialize_data_exec_in_post_unit(post_content_container: str, post_unit: PostUnit) -> bool:
    carousel_ratio_attr_index = post_content_container.find(CAROUSEL_RATIO_TECH_ATTR_1)
    if carousel_ratio_attr_index < 0:
        carousel_ratio_attr_index = post_content_container.find(CAROUSEL_RATIO_TECH_ATTR_2)
        if carousel_ratio_attr_index < 0:
            return False

    # обработка атрибута "Дата публикации новости"
    date_attr_index = post_content_container.find(DATE_TECH_ATTR_1, carousel_ratio_attr_index)
    if date_attr_index < 0:
        date_attr_index = post_content_container.find(DATE_TECH_ATTR_2, carousel_ratio_attr_index)
        if date_attr_index < 0:
            return False

    date_attr_colon_index = post_content_container.find(":", date_attr_index)
    date_attr_comma_index = post_content_container.find(",", date_attr_colon_index)

    date_attr_string_value = post_content_container[date_attr_colon_index + 1:date_attr_comma_index]
    date_attr_value = datetime.fromtimestamp(int(date_attr_string_value))

    # обработка атрибута "Идентификатор новости"
    id_attr_index = post_content_container.find(ID_TECH_ATTR_1, date_attr_comma_index)
    if id_attr_index < 0:
        id_attr_index = post_content_container.find(ID_TECH_ATTR_2, date_attr_comma_index)
        if id_attr_index < 0:
            return False

    id_attr_colon_index = post_content_container.find(":", id_attr_index)
    id_attr_comma_index = post_content_container.find(",", id_attr_colon_index)

    id_attr_string_value = post_content_container[id_attr_colon_index + 1:id_attr_comma_index]
    id_attr_value = int(id_attr_string_value)

    # обработка атрибута "Количество лайков"
    likes_attr_index = post_content_container.find(LIKES_TECH_ATTR_1, id_attr_comma_index)
    if likes_attr_index < 0:
        likes_attr_index = post_content_container.find(LIKES_TECH_ATTR_2, id_attr_comma_index)
        if likes_attr_index < 0:
            return False

    likes_attr_count_subattr_index = post_content_container.find(COUNT_TECH_ATTR_1, likes_attr_index)
    if likes_attr_count_subattr_index < 0:
        likes_attr_count_subattr_index = post_content_container.find(COUNT_TECH_ATTR_2, likes_attr_index)
        if likes_attr_count_subattr_index < 0:
            return False

    likes_attr_count_subattr_colon_index = post_content_container.find(":", likes_attr_count_subattr_index)
    likes_attr_count_subattr_comma_index = post_content_container.find(",", likes_attr_count_subattr_index)
    likes_attr_string_value = post_content_container[likes_attr_count_subattr_colon_index + 1:likes_attr_count_subattr_comma_index]
    likes_attr_value = int(likes_attr_string_value)

    # обработка атрибута "Количество репостов"
    reposts_attr_index = post_content_container.find(REPOSTS_TECH_ATTR_1, likes_attr_count_subattr_comma_index)
    if reposts_attr_index < 0:
        reposts_attr_index = post_content_container.find(LIKES_TECH_ATTR_2, likes_attr_count_subattr_comma_index)
        if reposts_attr_index < 0:
            return False

    reposts_attr_count_subattr_index = post_content_container.find(COUNT_TECH_ATTR_1, reposts_attr_index)
    if reposts_attr_count_subattr_index < 0:
        reposts_attr_count_subattr_index = post_content_container.find(COUNT_TECH_ATTR_2, reposts_attr_index)
        if reposts_attr_count_subattr_index < 0:
            return False

    reposts_attr_count_subattr_colon_index = post_content_container.find(":", reposts_attr_count_subattr_index)
    reposts_attr_count_subattr_comma_index = post_content_container.find("}", reposts_attr_count_subattr_index)
    reposts_attr_string_value = post_content_container[reposts_attr_count_subattr_colon_index + 1:reposts_attr_count_subattr_comma_index]
    reposts_attr_value = int(reposts_attr_string_value)

    # обработка атрибута "Текст новости"
    text_attr_index = post_content_container.find(TEXT_TECH_ATTR_1, reposts_attr_index)
    if text_attr_index < 0:
        text_attr_index = post_content_container.find(TEXT_TECH_ATTR_2, reposts_attr_index)
        if text_attr_index < 0:
            return False

    text_attr_colon_index = post_content_container.find(":", text_attr_index)
    text_attr_quot_index = post_content_container.find(HTML_QUOT, text_attr_colon_index + len(HTML_QUOT))
    text_attr_value = post_content_container[text_attr_colon_index + 1 + len(HTML_QUOT):text_attr_quot_index]
    splitted_text = text_attr_value.split(HTML_TAG_LINE_BREAK)
    text_attr_value = "\n".join(splitted_text)

    post_unit.id = id_attr_value
    post_unit.date = str(date_attr_value)
    post_unit.count_of_likes = likes_attr_value
    post_unit.count_of_reposts = reposts_attr_value
    post_unit.text = text_attr_value

    return True

conn = sqlite3.connect("news_posts.db")
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS NEWS_POSTS_ON_THE_WALL (
id INTEGER PRIMARY KEY,
date_of_publication TEXT,
count_of_likes INTEGER,
count_of_reposts INTEGER,
post_text TEXT)
''')

conn.commit()

cursor.execute('DELETE FROM NEWS_POSTS_ON_THE_WALL')

conn.commit()

posts_content: List[str] = list()
post_units: List[PostUnit] = [PostUnit(), PostUnit(), PostUnit(), PostUnit(), PostUnit(),\
                              PostUnit(), PostUnit(), PostUnit(), PostUnit(), PostUnit()]

news_counter = 10

while not news_counter > 60:
    test = urllib.request.Request(REQUEST_FOR_10_NEWS_ITEMS + str(news_counter),
                                  headers={
                                      "referer":"https://vk.com/novosti_moscow_vk",
                                      "priority":"u=1, i",
                                      "origin":"https://vk.com",
                                  },
                                  method="POST")

    resp = urllib.request.urlopen(test)
    string_result = resp.read().decode("cp1251")

    deserialize_response_in_list_of_post_content_container(string_result, posts_content)

    i = 0
    for post_content in posts_content:
        if i < 10:
            if deserialize_data_exec_in_post_unit(post_content, post_units[i]):
                i += 1

    for p in post_units:
        if len(p.text):
            cursor.execute('INSERT INTO NEWS_POSTS_ON_THE_WALL(id, date_of_publication, count_of_likes, count_of_reposts, post_text) VALUES(?, ?, ?, ?, ?)', (p.id, p.date, p.count_of_likes, p.count_of_reposts, p.text))
            conn.commit()

    posts_content.clear()

    news_counter += 10

cursor.execute('SELECT * FROM NEWS_POSTS_ON_THE_WALL')
news_items = cursor.fetchall()

for news_item in news_items:
    print(news_item)
conn.close()