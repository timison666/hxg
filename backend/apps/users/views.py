"""
用户认证 Views
"""
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from common.utils import response_success, response_error
from apps.users.serializers import UserSerializer, UserDetailSerializer
from apps.users.models import User, MemberWallet
import logging

logger = logging.getLogger(__name__)


class AuthViewSet(viewsets.ViewSet):
    """
    用户认证相关接口
    
    login: 登录
    logout: 登出
    register: 注册
    """
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """
        用户登录
        
        request body:
        {
            "username": "手机号/用户名",
            "password": "密码"
        }
        
        或微信登录:
        {
            "code": "微信登录 code",
            "login_type": "wechat"
        }
        """
        try:
            login_type = request.data.get('login_type', 'password')
            
            if login_type == 'wechat':
                # 微信登录逻辑（需要对接微信 API）
                code = request.data.get('code')
                if not code:
                    return Response(response_error('请提供微信登录 code'), 
                                  status=status.HTTP_400_BAD_REQUEST)
                
                # TODO: 调用微信 API 获取 openid
                # openid = wechat_service.get_openid(code)
                # user = User.objects.filter(openid=openid).first()
                
                # 临时实现：直接返回成功
                return Response(response_error('微信登录暂未实现，请使用账号密码登录'))
            
            else:
                # 账号密码登录
                username = request.data.get('username')
                password = request.data.get('password')
                
                if not username or not password:
                    return Response(response_error('请输入用户名和密码'), 
                                  status=status.HTTP_400_BAD_REQUEST)
                
                user = authenticate(username=username, password=password)
                
                if not user:
                    return Response(response_error('用户名或密码错误'), 
                                  status=status.HTTP_401_UNAUTHORIZED)
                
                if user.is_disabled:
                    return Response(response_error('账号已被禁用'), 
                                  status=status.HTTP_403_FORBIDDEN)
                
                # 生成 Token
                refresh = RefreshToken.for_user(user)
                
                # 更新最后登录时间
                user.last_login_at = timezone.now()
                user.save()
                
                # 记录登录日志
                from apps.system.models import LoginLog
                LoginLog.objects.create(
                    user_id=user.id,
                    username=user.username,
                    user_type='user',
                    login_ip=self.get_client_ip(request),
                    login_platform='api',
                    status='success'
                )
                
                return Response(response_success({
                    'token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                    'user': UserSerializer(user).data,
                    'expires_in': 7 * 24 * 60 * 60  # 7 天
                }))
                
        except Exception as e:
            logger.error(f'登录异常：{e}', exc_info=True)
            return Response(response_error(f'登录失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """
        用户登出
        """
        try:
            # 使 token 失效
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            return Response(response_success({'message': '登出成功'}))
            
        except Exception as e:
            logger.error(f'登出异常：{e}', exc_info=True)
            return Response(response_error(f'登出失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        """
        用户注册
        
        request body:
        {
            "phone": "手机号",
            "password": "密码",
            "code": "验证码"
        }
        """
        try:
            phone = request.data.get('phone')
            password = request.data.get('password')
            code = request.data.get('code')
            
            if not all([phone, password]):
                return Response(response_error('请填写完整信息'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # TODO: 验证短信验证码
            
            # 检查手机号是否已存在
            if User.objects.filter(phone=phone).exists():
                return Response(response_error('该手机号已注册'), 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # 创建用户
            user = User.objects.create_user(
                username=phone,
                phone=phone,
                password=password,
                nickname=f'棋友_{phone[-4:]}'
            )
            
            # 创建会员钱包
            MemberWallet.objects.create(user=user)
            
            # 发送新人福利
            # TODO: 发放优惠券
            
            return Response(response_success({
                'message': '注册成功',
                'user_id': user.id
            }), status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f'注册异常：{e}', exc_info=True)
            return Response(response_error(f'注册失败：{str(e)}'), 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get_client_ip(self, request):
        """获取客户端 IP"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """
    获取当前用户信息
    """
    try:
        user = request.user
        serializer = UserDetailSerializer(user)
        return Response(response_success(serializer.data))
    except Exception as e:
        logger.error(f'获取用户信息异常：{e}', exc_info=True)
        return Response(response_error(f'获取失败：{str(e)}'), 
                      status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """
    更新用户信息
    
    request body:
    {
        "nickname": "新昵称",
        "avatar": "头像 URL",
        "gender": "male/female/unknown"
    }
    """
    try:
        user = request.user
        data = request.data.copy()
        
        # 不允许修改的字段
        forbidden_fields = ['username', 'phone', 'is_disabled', 'member_level']
        for field in forbidden_fields:
            data.pop(field, None)
        
        serializer = UserSerializer(user, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(response_success(serializer.data))
        
        return Response(response_error(serializer.errors), 
                      status=status.HTTP_400_BAD_REQUEST)
                      
    except Exception as e:
        logger.error(f'更新用户信息异常：{e}', exc_info=True)
        return Response(response_error(f'更新失败：{str(e)}'), 
                      status=status.HTTP_500_INTERNAL_SERVER_ERROR)
