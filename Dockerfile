# 使用PyTorch基础镜像
FROM docker-register-registry-vpc.cn-shanghai.cr.aliyuncs.com/well-known/pytorch:2.6.0-cuda12.4-cudnn9-runtime as builder

ENV DEBIAN_FRONTEND=noninteractive

# 设置时区
RUN ln -fs /usr/share/zoneinfo/Asia/Shanghai /etc/localtime && \
    echo "Asia/Shanghai" > /etc/timezone

# 设置代理
ENV HTTP_PROXY=10.18.252.1:6152 HTTPS_PROXY=10.18.252.1:6152
RUN echo "代理设置完成: $HTTP_PROXY"


RUN apt-get update && apt-get install -y git curl

# 复制项目文件
COPY . /opt/promptenhancer-deployment
WORKDIR /opt/promptenhancer-deployment

# # 设置pip源
# ARG PIP_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple
# RUN echo "使用的pip源: $PIP_INDEX"

# # 先安装/固定 PyTorch
# RUN pip install --upgrade pip && \
#     pip install torch==2.8.0+cu128 --no-deps -i ${PIP_INDEX} && \
#     echo "Torch 已固定版本安装完成"

# # 再安装其他依赖（不动 torch）
# RUN pip install -r requirements.txt --no-deps -i ${PIP_INDEX} && \
#     echo "其他依赖安装完成"


# 设置pip源
ARG PIP_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple
RUN echo "使用的pip源: $PIP_INDEX"

# 安装 uv
RUN pip install --upgrade pip && pip install uv --index-url ${PIP_INDEX}

# 用 uv 替代 pip
RUN uv pip install --system --upgrade pip && \
    uv pip install --system torch==2.6.0 --no-deps --index-url ${PIP_INDEX} && \
    echo "Torch 已固定版本安装完成"

RUN uv pip install --system -r requirements.txt --no-deps --index-url ${PIP_INDEX} && \
    echo "其他依赖安装完成"



# 清除代理设置
ENV HTTP_PROXY="" HTTPS_PROXY=""
RUN echo "代理设置已清除"

# 打印检查
RUN echo "Python版本:" && python --version && \
    echo "已安装的pip包:" && pip list

# ENV OMP_NUM_THREADS=5
# ENV MKL_NUM_THREADS=5
# ENV NUMEXPR_NUM_THREADS=5
