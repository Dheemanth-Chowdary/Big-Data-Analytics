FROM ubuntu:22.04
ARG APACHE_BASE=https://archive.apache.org/dist
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      openjdk-8-jdk-headless mariadb-server python3 python3-pip \
      curl ca-certificates procps \
 && rm -rf /var/lib/apt/lists/* \
 && ln -s "$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")" /opt/java

# Each package is checked against its published checksum before it is used.
COPY scripts/get_package.sh /usr/local/bin/get_package
RUN sed -i 's/\r$//' /usr/local/bin/get_package && chmod +x /usr/local/bin/get_package
RUN get_package hadoop hadoop/common/hadoop-2.10.2/hadoop-2.10.2.tar.gz
RUN get_package hive hive/hive-2.3.9/apache-hive-2.3.9-bin.tar.gz
RUN get_package pig pig/pig-0.17.0/pig-0.17.0.tar.gz
RUN get_package hbase hbase/1.7.2/hbase-1.7.2-bin.tar.gz
RUN get_package sqoop sqoop/1.4.7/sqoop-1.4.7.bin__hadoop-2.6.0.tar.gz
RUN curl -fsSL --retry 5 -o /opt/sqoop/lib/mysql-connector-java-5.1.49.jar \
      https://repo1.maven.org/maven2/mysql/mysql-connector-java/5.1.49/mysql-connector-java-5.1.49.jar

COPY requirements-docker.txt /project/requirements.txt
RUN pip3 install --no-cache-dir -r /project/requirements.txt

ENV JAVA_HOME=/opt/java HADOOP_HOME=/opt/hadoop HIVE_HOME=/opt/hive \
    PIG_HOME=/opt/pig HBASE_HOME=/opt/hbase SQOOP_HOME=/opt/sqoop \
    HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop HADOOP_HEAPSIZE=512 \
    YARN_HEAPSIZE=384 USER=root PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8
ENV PATH=/opt/pig/bin:/opt/hbase/bin:/opt/sqoop/bin:$PATH
ENV PATH=/opt/java/bin:/opt/hadoop/bin:/opt/hadoop/sbin:/opt/hive/bin:$PATH

COPY conf/core-site.xml conf/hdfs-site.xml conf/mapred-site.xml conf/yarn-site.xml /opt/hadoop/etc/hadoop/
COPY conf/hive-site.xml /opt/hive/conf/
COPY conf/hbase-site.xml /opt/hbase/conf/
COPY scripts /project/scripts
COPY src /project/src
COPY config /project/config
COPY .streamlit /project/.streamlit
# Windows editors may add CR characters, which break Linux scripts.
RUN find /project/scripts /project/src /project/config -type f -exec sed -i 's/\r$//' {} + \
 && chmod +x /project/scripts/*.sh /project/src/*.py

WORKDIR /project
CMD ["/project/scripts/entrypoint.sh"]
