from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from datetime import datetime, timedelta
from decimal import Decimal
import re

app = Flask(__name__)
app.secret_key = 'root'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost/pingpang'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 数据库模型定义
class Campus(db.Model):
    """校区表"""
    __tablename__ = 'campus'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    description = db.Column(db.Text)
    table_count = db.Column(db.Integer, default=0)  # 球台数量
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    courses = db.relationship('Course', backref='campus_ref', lazy=True)

class User(db.Model):
    """用户表 - 支持三种角色"""
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, coach, student

    # 基本信息
    real_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    gender = db.Column(db.String(10))
    age = db.Column(db.Integer)

    # 状态字段
    status = db.Column(db.String(20), default='active')  # active, pending, inactive
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    coach_profile = db.relationship('CoachProfile', backref='user', uselist=False, lazy=True)
    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, lazy=True)

    def set_password(self, password):
        self.password = password

    def check_password(self, password):
        return self.password == password

    def validate_password(self, password):
        """验证密码强度：8-16位，包含字母、数字、特殊字符"""
        if len(password) < 8 or len(password) > 16:
            return False
        if not re.search(r'[a-zA-Z]', password):
            return False
        if not re.search(r'\d', password):
            return False
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False
        return True

class CoachProfile(db.Model):
    """教练员档案表"""
    __tablename__ = 'coach_profiles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # 教练信息
    level = db.Column(db.String(20), nullable=False)  # senior, intermediate, junior
    hourly_rate = db.Column(db.Numeric(10, 2), nullable=False)  # 课时费
    experience_years = db.Column(db.Integer)
    speciality = db.Column(db.String(255))  # 专长
    achievements = db.Column(db.Text)  # 比赛成绩
    photo_url = db.Column(db.String(255))  # 照片URL

    # 统计信息
    student_count = db.Column(db.Integer, default=0)  # 当前学员数
    max_students = db.Column(db.Integer, default=20)  # 最大学员数
    total_hours = db.Column(db.Integer, default=0)  # 总授课时长
    rating = db.Column(db.Numeric(3, 2), default=0.0)  # 评分

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    student_coaches = db.relationship('StudentCoach', foreign_keys='StudentCoach.coach_id', backref='coach_profile', lazy=True)
    courses = db.relationship('Course', backref='coach_profile', lazy=True)

class StudentProfile(db.Model):
    """学员档案表"""
    __tablename__ = 'student_profiles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # 学员信息
    level = db.Column(db.String(20), default='beginner')  # beginner, intermediate, advanced
    emergency_contact = db.Column(db.String(50))  # 紧急联系人
    emergency_phone = db.Column(db.String(20))  # 紧急联系电话
    medical_info = db.Column(db.Text)  # 健康状况

    # 账户信息
    balance = db.Column(db.Numeric(10, 2), default=0.0)  # 账户余额
    total_hours = db.Column(db.Integer, default=0)  # 总训练时长
    coach_count = db.Column(db.Integer, default=0)  # 当前教练数
    max_coaches = db.Column(db.Integer, default=2)  # 最大教练数

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    student_coaches = db.relationship('StudentCoach', foreign_keys='StudentCoach.student_id', backref='student_profile', lazy=True)
    bookings = db.relationship('Booking', backref='student_profile', lazy=True)

class StudentCoach(db.Model):
    """学员-教练关系表"""
    __tablename__ = 'student_coaches'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coach_profiles.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    approved_at = db.Column(db.DateTime)

    # 关系定义
    student = db.relationship('StudentProfile', foreign_keys=[student_id],
                             overlaps="student_coaches,student_profile", lazy=True)
    coach = db.relationship('CoachProfile', foreign_keys=[coach_id],
                           overlaps="coach_profile,student_coaches", lazy=True)

    # 唯一约束
    __table_args__ = (db.UniqueConstraint('student_id', 'coach_id', name='unique_student_coach'),)

class Course(db.Model):
    """课程表"""
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    campus_id = db.Column(db.Integer, db.ForeignKey('campus.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coach_profiles.id'), nullable=False)

    # 课程信息
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    course_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    table_number = db.Column(db.Integer)  # 球台号

    # 状态
    status = db.Column(db.String(20), default='available')  # available, booked, cancelled
    max_students = db.Column(db.Integer, default=1)  # 最大学员数
    current_students = db.Column(db.Integer, default=0)  # 当前学员数

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    bookings = db.relationship('Booking', backref='course', lazy=True)

class Booking(db.Model):
    """预约表"""
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)

    # 预约信息
    booking_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled, completed
    cost = db.Column(db.Numeric(10, 2), nullable=False)

    # 取消信息
    cancelled_at = db.Column(db.DateTime)
    cancel_reason = db.Column(db.String(255))

    # 关系
    payment = db.relationship('Payment', backref='booking', uselist=False, lazy=True)
    evaluations = db.relationship('Evaluation', backref='booking', lazy=True)

class Payment(db.Model):
    """支付记录表"""
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'))

    # 支付信息
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_type = db.Column(db.String(20), nullable=False)  # charge, course_fee, refund
    payment_method = db.Column(db.String(20), default='offline')  # offline, online
    description = db.Column(db.String(255))

    # 状态
    status = db.Column(db.String(20), default='completed')  # completed, pending, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    student = db.relationship('StudentProfile', backref='payments')

class Evaluation(db.Model):
    """评价表"""
    __tablename__ = 'evaluations'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    evaluator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 评价者
    evaluated_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 被评价者

    # 评价内容
    rating = db.Column(db.Integer, nullable=False)  # 1-5分
    content = db.Column(db.Text)
    evaluation_type = db.Column(db.String(20), nullable=False)  # coach_to_student, student_to_coach

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    evaluator = db.relationship('User', foreign_keys=[evaluator_id], backref='given_evaluations')
    evaluated = db.relationship('User', foreign_keys=[evaluated_id], backref='received_evaluations')

class SystemLog(db.Model):
    """系统日志表"""
    __tablename__ = 'system_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # 日志信息
    action = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    user = db.relationship('User', backref='logs')

class CancelRecord(db.Model):
    """取消记录表 - 用于跟踪每月取消次数"""
    __tablename__ = 'cancel_records'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)

    # 取消信息
    cancel_date = db.Column(db.Date, nullable=False)
    month_year = db.Column(db.String(7), nullable=False)  # 格式：2025-01
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    student = db.relationship('StudentProfile', backref='cancel_records')
    booking = db.relationship('Booking', backref='cancel_record', uselist=False)

# 权限控制装饰器
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            flash('需要管理员权限', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def coach_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or user.role != 'coach':
            flash('需要教练员权限', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or user.role != 'student':
            flash('需要学员权限', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    """支持多角色的装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            user = User.query.get(session['user_id'])
            if not user or user.role not in roles:
                flash('权限不足', 'error')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# 辅助函数
def log_action(action, description=None):
    """记录系统日志"""
    if 'user_id' in session:
        log = SystemLog(
            user_id=session['user_id'],
            action=action,
            description=description,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(log)
        db.session.commit()

def validate_password(password):
    """验证密码格式：8-16位，包含字母、数字和特殊字符"""
    if not password or len(password) < 8 or len(password) > 16:
        return False

    has_letter = re.search(r'[a-zA-Z]', password)
    has_digit = re.search(r'\d', password)
    has_special = re.search(r'[!@#$%^&*(),.?":{}|<>]', password)

    return bool(has_letter and has_digit and has_special)

def get_coach_hourly_rate(level):
    """根据教练等级获取课时费"""
    rates = {
        'senior': 200.0,
        'intermediate': 150.0,
        'junior': 80.0
    }
    return rates.get(level, 80.0)

def can_cancel_booking(student_id, booking_date):
    """检查是否可以取消预约"""
    # 检查是否提前24小时
    if booking_date - datetime.now() < timedelta(hours=24):
        return False, "取消预约需提前24小时"

    # 检查本月取消次数
    current_month = datetime.now().strftime('%Y-%m')
    cancel_count = CancelRecord.query.filter_by(
        student_id=student_id,
        month_year=current_month
    ).count()

    if cancel_count >= 3:
        return False, "本月取消次数已达上限（3次）"

    return True, ""

# 路由定义
@app.route('/')
def index():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user.role == 'admin':
            return redirect(url_for('admin_home'))
        elif user.role == 'coach':
            return redirect(url_for('coach_home'))
        elif user.role == 'student':
            return redirect(url_for('student_home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            # 检查用户状态
            if user.status != 'active':
                if user.status == 'pending':
                    flash('账户待审核，请等待管理员审核', 'warning')
                else:
                    flash('账户已被禁用，请联系管理员', 'error')
                return render_template('login.html')

            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            session['real_name'] = user.real_name

            log_action('用户登录', f'用户 {user.username} 登录系统')

            if user.role == 'admin':
                return redirect(url_for('admin_home'))
            elif user.role == 'coach':
                return redirect(url_for('coach_home'))
            elif user.role == 'student':
                return redirect(url_for('student_home'))
        else:
            flash('用户名或密码错误', 'error')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        role = request.form['role']
        real_name = request.form['real_name']
        phone = request.form.get('phone', '')
        email = request.form.get('email', '')
        gender = request.form.get('gender', '')
        age = request.form.get('age', type=int)

        # 验证密码
        if password != confirm_password:
            flash('两次输入的密码不一致', 'error')
            return render_template('register.html')

        user_temp = User()
        if not user_temp.validate_password(password):
            flash('密码必须8-16位，包含字母、数字、特殊字符', 'error')
            return render_template('register.html')

        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'error')
            return render_template('register.html')

        # 创建用户
        status = 'pending' if role == 'coach' else 'active'  # 教练需要审核
        user = User(
            username=username,
            role=role,
            real_name=real_name,
            phone=phone,
            email=email,
            gender=gender,
            age=age,
            status=status
        )
        user.set_password(password)

        db.session.add(user)
        db.session.flush()  # 获取用户ID

        # 创建对应的档案
        if role == 'coach':
            # 获取教练等级和其他信息
            level = request.form.get('level', 'junior')
            experience_years = request.form.get('experience_years', type=int, default=0)
            speciality = request.form.get('speciality', '')
            achievements = request.form.get('achievements', '')

            coach_profile = CoachProfile(
                user_id=user.id,
                level=level,
                hourly_rate=get_coach_hourly_rate(level),
                experience_years=experience_years,
                speciality=speciality,
                achievements=achievements
            )
            db.session.add(coach_profile)

        elif role == 'student':
            emergency_contact = request.form.get('emergency_contact', '')
            emergency_phone = request.form.get('emergency_phone', '')
            medical_info = request.form.get('medical_info', '')

            student_profile = StudentProfile(
                user_id=user.id,
                emergency_contact=emergency_contact,
                emergency_phone=emergency_phone,
                medical_info=medical_info
            )
            db.session.add(student_profile)

        db.session.commit()

        log_action('用户注册', f'新用户 {username} 注册，角色：{role}')

        if role == 'coach':
            flash('注册成功，请等待管理员审核', 'info')
        else:
            flash('注册成功，请登录', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/logout')
def logout():
    if 'user_id' in session:
        log_action('用户退出', f'用户 {session.get("username")} 退出系统')
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('login'))

# ==================== 管理员路由 ====================
@app.route('/admin/home')
@admin_required
def admin_home():
    user = User.query.get(session['user_id'])
    # 统计数据
    total_students = User.query.filter_by(role='student').count()
    total_coaches = User.query.filter_by(role='coach').count()
    pending_coaches = User.query.filter_by(role='coach', status='pending').count()
    total_campuses = Campus.query.count()

    stats = {
        'total_students': total_students,
        'total_coaches': total_coaches,
        'pending_coaches': pending_coaches,
        'total_campuses': total_campuses
    }

    return render_template('admin/home.html', user=user, stats=stats)

# ==================== 教练员路由 ====================
@app.route('/coach/home')
@coach_required
def coach_home():
    user = User.query.get(session['user_id'])
    coach_profile = user.coach_profile
    today = datetime.now()

    # 统计数据
    pending_applications = StudentCoach.query.filter_by(
        coach_id=coach_profile.id,
        status='pending'
    ).count()

    today_courses_count = Course.query.filter_by(
        coach_id=coach_profile.id,
        course_date=today.date()
    ).count()

    # 获取今日课程列表
    today_courses = Course.query.filter_by(
        coach_id=coach_profile.id,
        course_date=today.date()
    ).order_by(Course.start_time).all()

    # 获取最近的学员（最多5个）
    recent_students = db.session.query(StudentProfile, User).join(
        StudentCoach, StudentProfile.id == StudentCoach.student_id
    ).join(
        User, StudentProfile.user_id == User.id
    ).filter(
        StudentCoach.coach_id == coach_profile.id,
        StudentCoach.status == 'approved'
    ).order_by(StudentCoach.approved_at.desc()).limit(5).all()

    stats = {
        'student_count': coach_profile.student_count,
        'pending_applications': pending_applications,
        'today_courses': today_courses_count,
        'rating': float(coach_profile.rating) if coach_profile.rating else 0.0,
        'total_students': coach_profile.student_count
    }

    return render_template('coach/home.html',
                         user=user,
                         coach_profile=coach_profile,
                         stats=stats,
                         today=today,
                         today_courses=today_courses,
                         recent_students=recent_students)

@app.route('/coach/students')
@coach_required
def coach_students():
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()

    # 获取当前指导的学员
    current_students = db.session.query(StudentCoach, StudentProfile, User).join(
        StudentProfile, StudentCoach.student_id == StudentProfile.id
    ).join(
        User, StudentProfile.user_id == User.id
    ).filter(
        StudentCoach.coach_id == coach_profile.id,
        StudentCoach.status == 'approved'
    ).all()

    # 获取待审核的申请
    pending_applications = db.session.query(StudentCoach, StudentProfile, User).join(
        StudentProfile, StudentCoach.student_id == StudentProfile.id
    ).join(
        User, StudentProfile.user_id == User.id
    ).filter(
        StudentCoach.coach_id == coach_profile.id,
        StudentCoach.status == 'pending'
    ).all()

    stats = {
        'active_students': len(current_students),
        'pending_applications': len(pending_applications),
        'week_courses': 0,  # TODO: 计算本周课程数
        'average_rating': float(coach_profile.rating) if coach_profile else 0.0
    }

    return render_template('coach/students.html',
                         current_students=current_students,
                         pending_applications=pending_applications,
                         stats=stats,
                         coach_profile=coach_profile)

@app.route('/coach/students/approve/<int:application_id>')
@coach_required
def coach_approve_student(application_id):
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()
    application = StudentCoach.query.get_or_404(application_id)

    # 验证申请是否属于当前教练
    if application.coach_id != coach_profile.id:
        flash('无权限操作此申请', 'error')
        return redirect(url_for('coach_students'))

    # 检查教练学员数量限制
    current_count = StudentCoach.query.filter_by(
        coach_id=coach_profile.id,
        status='approved'
    ).count()

    if current_count >= 20:
        flash('您指导的学员已达到上限（20名）', 'error')
        return redirect(url_for('coach_students'))

    application.status = 'approved'
    coach_profile.student_count += 1
    db.session.commit()

    log_action('审核学员申请', f'教练审核通过学员申请：{application.student.user.real_name}')
    flash('学员申请审核通过', 'success')
    return redirect(url_for('coach_students'))

@app.route('/coach/students/reject/<int:application_id>')
@coach_required
def coach_reject_student(application_id):
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()
    application = StudentCoach.query.get_or_404(application_id)

    # 验证申请是否属于当前教练
    if application.coach_id != coach_profile.id:
        flash('无权限操作此申请', 'error')
        return redirect(url_for('coach_students'))

    application.status = 'rejected'
    db.session.commit()

    log_action('审核学员申请', f'教练拒绝学员申请：{application.student.user.real_name}')
    flash('学员申请已拒绝', 'success')
    return redirect(url_for('coach_students'))

@app.route('/coach/courses')
@coach_required
def coach_courses():
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()

    # 获取教练的课程
    courses = db.session.query(Course, Campus).join(
        Campus, Course.campus_id == Campus.id
    ).filter(
        Course.coach_id == coach_profile.id
    ).order_by(Course.course_date.desc(), Course.start_time.desc()).all()

    # 获取所有校区供选择
    campuses = Campus.query.all()

    # 获取今天的日期
    from datetime import datetime as dt
    today = dt.now()

    return render_template('coach/courses.html', courses=courses, coach_profile=coach_profile, campuses=campuses, today=today)

@app.route('/coach/courses/add', methods=['POST'])
@coach_required
def coach_add_course():
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()

    title = request.form['title']
    description = request.form.get('description', '')
    campus_id = request.form.get('campus_id', type=int)
    course_date = request.form['course_date']
    start_time = request.form['start_time']
    end_time = request.form['end_time']
    table_number = request.form.get('table_number', type=int)
    max_students = request.form.get('max_students', type=int, default=1)

    # 验证时间
    from datetime import datetime as dt
    try:
        course_date_obj = dt.strptime(course_date, '%Y-%m-%d').date()
        start_time_obj = dt.strptime(start_time, '%H:%M').time()
        end_time_obj = dt.strptime(end_time, '%H:%M').time()

        if start_time_obj >= end_time_obj:
            flash('结束时间必须晚于开始时间', 'error')
            return redirect(url_for('coach_courses'))

        if course_date_obj < dt.now().date():
            flash('课程日期不能早于今天', 'error')
            return redirect(url_for('coach_courses'))

    except ValueError:
        flash('日期或时间格式错误', 'error')
        return redirect(url_for('coach_courses'))

    # 创建课程
    course = Course(
        campus_id=campus_id,
        coach_id=coach_profile.id,
        title=title,
        description=description,
        course_date=course_date_obj,
        start_time=start_time_obj,
        end_time=end_time_obj,
        table_number=table_number,
        max_students=max_students,
        status='available'
    )

    db.session.add(course)
    db.session.commit()

    log_action('安排课程', f'教练安排课程：{title}')
    flash('课程安排成功', 'success')
    return redirect(url_for('coach_courses'))

@app.route('/coach/courses/cancel/<int:course_id>')
@coach_required
def coach_cancel_course(course_id):
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()
    course = Course.query.get_or_404(course_id)

    # 验证课程是否属于当前教练
    if course.coach_id != coach_profile.id:
        flash('无权限操作此课程', 'error')
        return redirect(url_for('coach_courses'))

    # 检查课程状态
    if course.status != 'available':
        flash('只能取消可预约状态的课程', 'error')
        return redirect(url_for('coach_courses'))

    # 检查是否有学员已预约
    if course.current_students > 0:
        flash('该课程已有学员预约，无法取消', 'error')
        return redirect(url_for('coach_courses'))

    # 取消课程
    course.status = 'cancelled'
    db.session.commit()

    log_action('取消课程', f'教练取消课程：{course.title}')
    flash('课程已取消', 'success')
    return redirect(url_for('coach_courses'))

@app.route('/coach/courses/complete/<int:course_id>')
@coach_required
def coach_complete_course(course_id):
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()
    course = Course.query.get_or_404(course_id)

    # 验证课程是否属于当前教练
    if course.coach_id != coach_profile.id:
        flash('无权限操作此课程', 'error')
        return redirect(url_for('coach_courses'))

    # 检查课程状态
    if course.status not in ['booked', 'available']:
        flash('只能标记可预约或已预约的课程为完成', 'error')
        return redirect(url_for('coach_courses'))

    # 检查课程是否已经结束
    from datetime import datetime as dt, timedelta
    course_end_datetime = dt.combine(course.course_date, course.end_time)
    if course_end_datetime > dt.now():
        flash('课程尚未结束，无法标记为完成', 'error')
        return redirect(url_for('coach_courses'))

    # 标记课程为已完成
    course.status = 'completed'
    db.session.commit()

    log_action('完成课程', f'教练标记课程完成：{course.title}')
    flash('课程已标记为完成', 'success')
    return redirect(url_for('coach_courses'))

@app.route('/coach/evaluations')
@coach_required
def coach_evaluations():
    coach_profile = CoachProfile.query.filter_by(user_id=session['user_id']).first()

    # 获取教练收到的评价
    evaluations = db.session.query(Evaluation, User, Booking, Course).join(
        User, Evaluation.evaluator_id == User.id
    ).join(
        Booking, Evaluation.booking_id == Booking.id
    ).join(
        Course, Booking.course_id == Course.id
    ).filter(
        Evaluation.evaluated_id == session['user_id'],
        Evaluation.evaluation_type == 'student_to_coach'
    ).order_by(Evaluation.created_at.desc()).all()

    return render_template('coach/evaluations.html', evaluations=evaluations, coach_profile=coach_profile)

@app.route('/coach/profile', methods=['GET', 'POST'])
@coach_required
def coach_profile():
    user = User.query.get(session['user_id'])
    coach_profile = user.coach_profile

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_info':
            user.real_name = request.form['real_name']
            user.phone = request.form.get('phone', '')
            user.email = request.form.get('email', '')
            user.gender = request.form.get('gender', '')
            user.age = request.form.get('age', type=int)

            coach_profile.speciality = request.form.get('speciality', '')
            coach_profile.achievements = request.form.get('achievements', '')
            coach_profile.experience_years = request.form.get('experience_years', type=int)

            user.updated_at = datetime.utcnow()
            db.session.commit()
            log_action('更新个人信息', '教练更新个人信息')
            flash('个人信息更新成功', 'success')

        elif action == 'change_password':
            old_password = request.form['old_password']
            new_password = request.form['new_password']
            confirm_password = request.form['confirm_password']

            if user.password != old_password:
                flash('原密码错误', 'error')
            elif new_password != confirm_password:
                flash('两次输入的新密码不一致', 'error')
            elif not validate_password(new_password):
                flash('密码必须8-16位，包含字母、数字、特殊字符', 'error')
            else:
                user.password = new_password
                user.updated_at = datetime.utcnow()
                db.session.commit()
                log_action('修改密码', '教练修改密码')
                flash('密码修改成功', 'success')

    return render_template('coach/profile.html', user=user, coach_profile=coach_profile)

# ==================== 学员路由 ====================
@app.route('/student/home')
@student_required
def student_home():
    user = User.query.get(session['user_id'])
    student_profile = user.student_profile

    # 获取我的教练
    my_coaches = db.session.query(CoachProfile, User).join(
        StudentCoach, CoachProfile.id == StudentCoach.coach_id
    ).join(
        User, CoachProfile.user_id == User.id
    ).filter(
        StudentCoach.student_id == student_profile.id,
        StudentCoach.status == 'approved'
    ).all()

    # 最近的预约
    recent_bookings = db.session.query(Booking, Course, CoachProfile, User).join(
        Course, Booking.course_id == Course.id
    ).join(
        CoachProfile, Course.coach_id == CoachProfile.id
    ).join(
        User, CoachProfile.user_id == User.id
    ).filter(
        Booking.student_id == student_profile.id
    ).order_by(Course.course_date.desc(), Course.start_time.desc()).limit(5).all()

    # 计算待上课程数量（未来的已预约课程）
    from datetime import datetime as dt
    upcoming_courses = db.session.query(Booking).join(
        Course, Booking.course_id == Course.id
    ).filter(
        Booking.student_id == student_profile.id,
        Course.course_date >= dt.now().date(),
        Booking.status == 'confirmed'
    ).count()

    # 计算本月取消次数
    current_month = dt.now().strftime('%Y-%m')
    cancel_count = CancelRecord.query.filter_by(
        student_id=student_profile.id,
        month_year=current_month
    ).count()

    stats = {
        'balance': float(student_profile.balance),
        'coach_count': student_profile.coach_count,
        'total_hours': student_profile.total_hours,
        'upcoming_courses': upcoming_courses,
        'cancel_count': cancel_count
    }

    return render_template('student/home.html',
                         user=user,
                         student_profile=student_profile,
                         my_coaches=my_coaches,
                         recent_bookings=recent_bookings,
                         stats=stats)

@app.route('/student/coaches')
@student_required
def student_coaches():
    level = request.args.get('level', '')
    price_range = request.args.get('price_range', '')
    rating = request.args.get('rating', '')

    # 获取所有可选教练
    query = db.session.query(CoachProfile, User).join(
        User, CoachProfile.user_id == User.id
    ).filter(
        User.status == 'active',
        CoachProfile.student_count < 20  # 教练学员数量限制
    )

    # 筛选条件
    if level:
        query = query.filter(CoachProfile.level == level)

    if price_range:
        if price_range == '0-100':
            query = query.filter(CoachProfile.hourly_rate <= 100)
        elif price_range == '100-150':
            query = query.filter(CoachProfile.hourly_rate.between(100, 150))
        elif price_range == '150-200':
            query = query.filter(CoachProfile.hourly_rate.between(150, 200))
        elif price_range == '200+':
            query = query.filter(CoachProfile.hourly_rate >= 200)

    if rating:
        min_rating = float(rating.replace('+', ''))
        query = query.filter(CoachProfile.rating >= min_rating)

    available_coaches = query.all()

    # 获取当前学员已选择的教练
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    selected_coaches = db.session.query(StudentCoach, CoachProfile, User).join(
        CoachProfile, StudentCoach.coach_id == CoachProfile.id
    ).join(
        User, CoachProfile.user_id == User.id
    ).filter(
        StudentCoach.student_id == student_profile.id,
        StudentCoach.status.in_(['pending', 'approved'])
    ).all()

    selected_coach_ids = [sc.coach_id for sc, _, _ in selected_coaches]

    return render_template('student/coaches.html',
                         available_coaches=available_coaches,
                         selected_coaches=selected_coaches,
                         selected_coach_ids=selected_coach_ids,
                         level=level,
                         price_range=price_range,
                         rating=rating)

@app.route('/student/coaches/select/<int:coach_id>')
@student_required
def student_select_coach(coach_id):
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    coach_profile = CoachProfile.query.get_or_404(coach_id)

    # 检查学员教练数量限制
    current_count = StudentCoach.query.filter_by(
        student_id=student_profile.id
    ).filter(StudentCoach.status.in_(['pending', 'approved'])).count()

    if current_count >= 2:
        flash('您最多只能选择2位教练', 'error')
        return redirect(url_for('student_coaches'))

    # 检查是否已经选择过这个教练
    existing = StudentCoach.query.filter_by(
        student_id=student_profile.id,
        coach_id=coach_id
    ).first()

    if existing:
        flash('您已经选择过这位教练', 'error')
        return redirect(url_for('student_coaches'))

    # 检查教练学员数量限制
    if coach_profile.student_count >= 20:
        flash('该教练指导的学员已达到上限', 'error')
        return redirect(url_for('student_coaches'))

    # 创建申请
    application = StudentCoach(
        student_id=student_profile.id,
        coach_id=coach_id,
        status='pending'
    )

    db.session.add(application)
    db.session.commit()

    log_action('选择教练', f'学员申请选择教练：{coach_profile.user.real_name}')
    flash('教练选择申请已提交，等待教练审核', 'success')
    return redirect(url_for('student_coaches'))

@app.route('/student/coaches/cancel/<int:application_id>')
@student_required
def student_cancel_coach(application_id):
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    application = StudentCoach.query.get_or_404(application_id)

    # 验证申请是否属于当前学员
    if application.student_id != student_profile.id:
        flash('无权限操作此申请', 'error')
        return redirect(url_for('student_coaches'))

    coach_name = application.coach.user.real_name

    # 如果是已批准的关系，需要更新教练的学员数量
    if application.status == 'approved':
        application.coach.student_count -= 1

    db.session.delete(application)
    db.session.commit()

    log_action('取消教练选择', f'学员取消选择教练：{coach_name}')
    flash('教练选择已取消', 'success')
    return redirect(url_for('student_coaches'))

@app.route('/student/bookings')
@student_required
def student_bookings():
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()

    # 获取学员的预约记录
    bookings = db.session.query(Booking, Course, CoachProfile, User, Campus).join(
        Course, Booking.course_id == Course.id
    ).join(
        CoachProfile, Course.coach_id == CoachProfile.id
    ).join(
        User, CoachProfile.user_id == User.id
    ).join(
        Campus, Course.campus_id == Campus.id
    ).filter(
        Booking.student_id == student_profile.id
    ).order_by(Course.course_date.desc(), Course.start_time.desc()).all()

    # 获取可预约的课程（学员已选择的教练的课程）
    my_coaches = db.session.query(StudentCoach).filter_by(
        student_id=student_profile.id,
        status='approved'
    ).all()

    coach_ids = [sc.coach_id for sc in my_coaches]

    available_courses = []
    if coach_ids:
        available_courses = db.session.query(Course, CoachProfile, User, Campus).join(
            CoachProfile, Course.coach_id == CoachProfile.id
        ).join(
            User, CoachProfile.user_id == User.id
        ).join(
            Campus, Course.campus_id == Campus.id
        ).filter(
            Course.coach_id.in_(coach_ids),
            Course.status == 'available',
            Course.course_date >= datetime.now().date(),
            Course.current_students < Course.max_students
        ).order_by(Course.course_date.asc(), Course.start_time.asc()).all()

    return render_template('student/bookings.html',
                         bookings=bookings,
                         available_courses=available_courses,
                         student_profile=student_profile,
                         today=datetime.now())

@app.route('/student/bookings/book/<int:course_id>')
@student_required
def student_book_course(course_id):
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    course = Course.query.get_or_404(course_id)

    # 检查课程是否可预约
    if course.status != 'available':
        flash('该课程不可预约', 'error')
        return redirect(url_for('student_bookings'))

    if course.current_students >= course.max_students:
        flash('该课程已满员', 'error')
        return redirect(url_for('student_bookings'))

    # 检查是否已经预约过
    existing_booking = Booking.query.filter_by(
        student_id=student_profile.id,
        course_id=course_id
    ).first()

    if existing_booking:
        flash('您已经预约过这个课程', 'error')
        return redirect(url_for('student_bookings'))

    # 检查余额是否足够
    if student_profile.balance < course.coach_profile.hourly_rate:
        flash('账户余额不足，请先充值', 'error')
        return redirect(url_for('student_payments'))

    # 创建预约
    booking = Booking(
        student_id=student_profile.id,
        course_id=course_id,
        status='confirmed',
        cost=course.coach_profile.hourly_rate
    )

    # 扣除费用
    student_profile.balance -= course.coach_profile.hourly_rate

    # 更新课程学员数
    course.current_students += 1

    # 创建支付记录
    payment = Payment(
        student_id=student_profile.id,
        amount=course.coach_profile.hourly_rate,
        payment_type='course_fee',
        payment_method='balance',
        description=f'预约课程：{course.title}',
        status='completed'
    )

    db.session.add(booking)
    db.session.add(payment)
    db.session.commit()

    log_action('预约课程', f'学员预约课程：{course.title}')
    flash('课程预约成功', 'success')
    return redirect(url_for('student_bookings'))

@app.route('/student/payments')
@student_required
def student_payments():
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()

    # 获取支付记录
    payments = db.session.query(Payment).filter_by(
        student_id=student_profile.id
    ).order_by(Payment.created_at.desc()).all()

    # 统计数据
    total_charge = sum(p.amount for p in payments if p.payment_type == 'charge')
    total_spent = sum(p.amount for p in payments if p.payment_type == 'course_fee')
    total_refund = sum(p.amount for p in payments if p.payment_type == 'refund')

    stats = {
        'current_balance': float(student_profile.balance),
        'total_charge': float(total_charge),
        'total_spent': float(total_spent),
        'total_refund': float(total_refund)
    }

    return render_template('student/payments.html',
                         payments=payments,
                         stats=stats,
                         student_profile=student_profile)

@app.route('/student/payments/charge', methods=['POST'])
@student_required
def student_charge():
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    amount = request.form.get('amount', type=float)

    if not amount or amount <= 0:
        flash('请输入有效的充值金额', 'error')
        return redirect(url_for('student_payments'))

    # 创建充值记录
    payment = Payment(
        student_id=student_profile.id,
        amount=amount,
        payment_type='charge',
        payment_method='online',  # 假设是在线支付
        description='账户充值',
        status='completed'
    )

    # 更新余额
    student_profile.balance += Decimal(str(amount))

    db.session.add(payment)
    db.session.commit()

    log_action('账户充值', f'学员充值：{amount}元')
    flash(f'充值成功！当前余额：¥{student_profile.balance:.2f}', 'success')
    return redirect(url_for('student_payments'))

@app.route('/student/evaluations')
@student_required
def student_evaluations():
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()

    # 获取学员的评价记录
    evaluations = db.session.query(Evaluation, User, Booking, Course, CoachProfile).join(
        User, Evaluation.evaluated_id == User.id
    ).join(
        Booking, Evaluation.booking_id == Booking.id
    ).join(
        Course, Booking.course_id == Course.id
    ).join(
        CoachProfile, Course.coach_id == CoachProfile.id
    ).filter(
        Evaluation.evaluator_id == session['user_id'],
        Evaluation.evaluation_type == 'student_to_coach'
    ).order_by(Evaluation.created_at.desc()).all()

    # 获取待评价的课程（已完成但未评价的课程）
    from datetime import datetime as dt
    evaluated_booking_ids = [eval[2].id for eval in evaluations]  # 已评价的预约ID

    pending_evaluations = db.session.query(Booking, Course, CoachProfile, User).join(
        Course, Booking.course_id == Course.id
    ).join(
        CoachProfile, Course.coach_id == CoachProfile.id
    ).join(
        User, CoachProfile.user_id == User.id
    ).filter(
        Booking.student_id == student_profile.id,
        Booking.status == 'confirmed',
        Course.status == 'completed',  # 只显示已完成的课程
        ~Booking.id.in_(evaluated_booking_ids)  # 未评价的
    ).order_by(Course.course_date.desc()).all()

    return render_template('student/evaluations.html',
                         evaluations=evaluations,
                         pending_evaluations=pending_evaluations,
                         student_profile=student_profile)

@app.route('/student/evaluations/add', methods=['POST'])
@student_required
def student_add_evaluation():
    booking_id = request.form.get('booking_id', type=int)
    rating = request.form.get('rating', type=int)
    content = request.form.get('content', '')

    # 验证预约是否存在且属于当前学员
    student_profile = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    booking = Booking.query.get_or_404(booking_id)

    if booking.student_id != student_profile.id:
        flash('无权限评价此课程', 'error')
        return redirect(url_for('student_evaluations'))

    # 检查是否已经评价过
    existing_evaluation = Evaluation.query.filter_by(
        booking_id=booking_id,
        evaluator_id=session['user_id'],
        evaluation_type='student_to_coach'
    ).first()

    if existing_evaluation:
        flash('您已经评价过这个课程了', 'warning')
        return redirect(url_for('student_evaluations'))

    # 获取课程和教练信息
    course = Course.query.get(booking.course_id)
    coach_profile = CoachProfile.query.get(course.coach_id)

    # 创建评价
    evaluation = Evaluation(
        booking_id=booking_id,
        evaluator_id=session['user_id'],
        evaluated_id=coach_profile.user_id,
        rating=rating,
        content=content,
        evaluation_type='student_to_coach'
    )

    db.session.add(evaluation)

    # 更新教练的平均评分
    coach_evaluations = Evaluation.query.filter_by(
        evaluated_id=coach_profile.user_id,
        evaluation_type='student_to_coach'
    ).all()

    if coach_evaluations:
        avg_rating = sum(eval.rating for eval in coach_evaluations) / len(coach_evaluations)
        coach_profile.rating = round(avg_rating, 1)

    db.session.commit()

    log_action('提交评价', f'学员评价教练：{coach_profile.user.real_name}，评分：{rating}分')
    flash('评价提交成功，感谢您的反馈！', 'success')
    return redirect(url_for('student_evaluations'))

@app.route('/student/profile', methods=['GET', 'POST'])
@student_required
def student_profile():
    user = User.query.get(session['user_id'])
    student_profile = user.student_profile

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_info':
            user.real_name = request.form['real_name']
            user.phone = request.form.get('phone', '')
            user.email = request.form.get('email', '')
            user.gender = request.form.get('gender', '')
            user.age = request.form.get('age', type=int)

            student_profile.emergency_contact = request.form.get('emergency_contact', '')
            student_profile.emergency_phone = request.form.get('emergency_phone', '')
            student_profile.medical_info = request.form.get('medical_info', '')

            user.updated_at = datetime.utcnow()
            db.session.commit()
            log_action('更新个人信息', '学员更新个人信息')
            flash('个人信息更新成功', 'success')

        elif action == 'change_password':
            old_password = request.form['old_password']
            new_password = request.form['new_password']
            confirm_password = request.form['confirm_password']

            if user.password != old_password:
                flash('原密码错误', 'error')
            elif new_password != confirm_password:
                flash('两次输入的新密码不一致', 'error')
            elif not validate_password(new_password):
                flash('密码必须8-16位，包含字母、数字、特殊字符', 'error')
            else:
                user.password = new_password
                user.updated_at = datetime.utcnow()
                db.session.commit()
                log_action('修改密码', '学员修改密码')
                flash('密码修改成功', 'success')

    return render_template('student/profile.html', user=user, student_profile=student_profile)

# ==================== 管理员功能路由 ====================
@app.route('/admin/campus')
@admin_required
def admin_campus():
    campuses = Campus.query.all()
    return render_template('admin/campus.html', campuses=campuses)

@app.route('/admin/campus/add', methods=['POST'])
@admin_required
def admin_campus_add():
    name = request.form['name']
    address = request.form['address']
    phone = request.form.get('phone', '')
    description = request.form.get('description', '')
    table_count = request.form.get('table_count', type=int, default=0)

    campus = Campus(
        name=name,
        address=address,
        phone=phone,
        description=description,
        table_count=table_count
    )

    db.session.add(campus)
    db.session.commit()

    log_action('添加校区', f'添加校区：{name}')
    flash('校区添加成功', 'success')
    return redirect(url_for('admin_campus'))

@app.route('/admin/campus/edit/<int:campus_id>', methods=['POST'])
@admin_required
def admin_campus_edit(campus_id):
    campus = Campus.query.get_or_404(campus_id)

    campus.name = request.form['name']
    campus.address = request.form['address']
    campus.phone = request.form.get('phone', '')
    campus.description = request.form.get('description', '')
    campus.table_count = request.form.get('table_count', type=int, default=0)

    db.session.commit()

    log_action('编辑校区', f'编辑校区：{campus.name}')
    flash('校区信息更新成功', 'success')
    return redirect(url_for('admin_campus'))

@app.route('/admin/campus/delete/<int:campus_id>')
@admin_required
def admin_campus_delete(campus_id):
    campus = Campus.query.get_or_404(campus_id)

    # 检查是否有关联的课程
    if campus.courses:
        flash('该校区还有关联的课程，无法删除', 'error')
        return redirect(url_for('admin_campus'))

    campus_name = campus.name
    db.session.delete(campus)
    db.session.commit()

    log_action('删除校区', f'删除校区：{campus_name}')
    flash('校区删除成功', 'success')
    return redirect(url_for('admin_campus'))

@app.route('/admin/users')
@admin_required
def admin_users():
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')

    query = User.query

    if role_filter:
        query = query.filter_by(role=role_filter)
    if status_filter:
        query = query.filter_by(status=status_filter)

    users = query.order_by(User.created_at.desc()).all()

    # 获取统计信息
    stats = {
        'total': User.query.count(),
        'students': User.query.filter_by(role='student').count(),
        'coaches': User.query.filter_by(role='coach').count(),
        'admins': User.query.filter_by(role='admin').count(),
        'pending': User.query.filter_by(status='pending').count(),
        'active': User.query.filter_by(status='active').count(),
        'inactive': User.query.filter_by(status='inactive').count()
    }

    return render_template('admin/users.html', users=users, stats=stats,
                         role_filter=role_filter, status_filter=status_filter)

@app.route('/admin/users/approve/<int:user_id>')
@admin_required
def admin_users_approve(user_id):
    user = User.query.get_or_404(user_id)

    if user.status != 'pending':
        flash('该用户状态不是待审核', 'error')
        return redirect(url_for('admin_users'))

    user.status = 'active'
    user.updated_at = datetime.utcnow()
    db.session.commit()

    log_action('审核用户', f'审核通过用户：{user.username}')
    flash(f'用户 {user.real_name} 审核通过', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/reject/<int:user_id>')
@admin_required
def admin_users_reject(user_id):
    user = User.query.get_or_404(user_id)

    if user.status != 'pending':
        flash('该用户状态不是待审核', 'error')
        return redirect(url_for('admin_users'))

    # 删除用户及相关档案
    if user.coach_profile:
        db.session.delete(user.coach_profile)
    if user.student_profile:
        db.session.delete(user.student_profile)

    username = user.username
    db.session.delete(user)
    db.session.commit()

    log_action('拒绝用户', f'拒绝用户注册：{username}')
    flash(f'用户 {username} 注册申请已拒绝', 'info')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/toggle/<int:user_id>')
@admin_required
def admin_users_toggle(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == session['user_id']:
        flash('不能修改自己的状态', 'error')
        return redirect(url_for('admin_users'))

    if user.status == 'active':
        user.status = 'inactive'
        action = '禁用'
    else:
        user.status = 'active'
        action = '启用'

    user.updated_at = datetime.utcnow()
    db.session.commit()

    log_action(f'{action}用户', f'{action}用户：{user.username}')
    flash(f'用户 {user.real_name} 已{action}', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/delete/<int:user_id>')
@admin_required
def admin_users_delete(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == session['user_id']:
        flash('不能删除自己的账户', 'error')
        return redirect(url_for('admin_users'))

    # 删除相关数据
    if user.coach_profile:
        # 删除学员-教练关系
        StudentCoach.query.filter_by(coach_id=user.coach_profile.id).delete()
        db.session.delete(user.coach_profile)

    if user.student_profile:
        # 删除预约记录
        Booking.query.filter_by(student_id=user.student_profile.id).delete()
        # 删除学员-教练关系
        StudentCoach.query.filter_by(student_id=user.student_profile.id).delete()
        # 删除支付记录
        Payment.query.filter_by(student_id=user.student_profile.id).delete()
        db.session.delete(user.student_profile)

    username = user.username
    real_name = user.real_name
    db.session.delete(user)
    db.session.commit()

    log_action('删除用户', f'删除用户：{username}')
    flash(f'用户 {real_name} 删除成功', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/courses')
@admin_required
def admin_courses():
    campus_id = request.args.get('campus_id', type=int)
    coach_id = request.args.get('coach_id', type=int)
    date_filter = request.args.get('date')

    query = db.session.query(Course, Campus, CoachProfile, User).join(
        Campus, Course.campus_id == Campus.id
    ).join(
        CoachProfile, Course.coach_id == CoachProfile.id
    ).join(
        User, CoachProfile.user_id == User.id
    )

    if campus_id:
        query = query.filter(Course.campus_id == campus_id)
    if coach_id:
        query = query.filter(Course.coach_id == coach_id)
    if date_filter:
        query = query.filter(Course.course_date == date_filter)

    courses = query.order_by(Course.course_date.desc(), Course.start_time.desc()).all()

    # 获取筛选选项
    campuses = Campus.query.all()
    coaches = db.session.query(CoachProfile, User).join(
        User, CoachProfile.user_id == User.id
    ).filter(User.status == 'active').all()

    return render_template('admin/courses.html', courses=courses,
                         campuses=campuses, coaches=coaches,
                         campus_id=campus_id, coach_id=coach_id, date_filter=date_filter)

@app.route('/admin/payments')
@admin_required
def admin_payments():
    payment_type = request.args.get('type', '')
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    query = db.session.query(Payment, StudentProfile, User).join(
        StudentProfile, Payment.student_id == StudentProfile.id
    ).join(
        User, StudentProfile.user_id == User.id
    )

    if payment_type:
        query = query.filter(Payment.payment_type == payment_type)
    if date_from:
        query = query.filter(Payment.created_at >= date_from)
    if date_to:
        query = query.filter(Payment.created_at <= date_to + ' 23:59:59')

    payments = query.order_by(Payment.created_at.desc()).all()

    # 统计信息
    total_charge = db.session.query(db.func.sum(Payment.amount)).filter_by(payment_type='charge').scalar() or 0
    total_course_fee = db.session.query(db.func.sum(Payment.amount)).filter_by(payment_type='course_fee').scalar() or 0
    total_refund = db.session.query(db.func.sum(Payment.amount)).filter_by(payment_type='refund').scalar() or 0

    stats = {
        'total_charge': float(total_charge),
        'total_course_fee': float(total_course_fee),
        'total_refund': float(total_refund),
        'net_income': float(total_charge - total_refund)
    }

    # 获取所有学员用于添加支付记录
    students = db.session.query(StudentProfile, User).join(
        User, StudentProfile.user_id == User.id
    ).filter(User.status == 'active').all()

    return render_template('admin/payments.html', payments=payments, stats=stats,
                         payment_type=payment_type, date_from=date_from, date_to=date_to,
                         students=students)

@app.route('/admin/payments/add', methods=['POST'])
@admin_required
def admin_payments_add():
    student_id = request.form.get('student_id', type=int)
    amount = request.form.get('amount', type=float)
    payment_type = request.form['payment_type']
    description = request.form.get('description', '')

    student_profile = StudentProfile.query.get_or_404(student_id)

    # 创建支付记录
    payment = Payment(
        student_id=student_id,
        amount=amount,
        payment_type=payment_type,
        payment_method='offline',
        description=description,
        status='completed'
    )

    # 更新学员余额
    if payment_type == 'charge':
        student_profile.balance += Decimal(str(amount))
    elif payment_type == 'refund':
        student_profile.balance -= Decimal(str(amount))

    db.session.add(payment)
    db.session.commit()

    log_action('添加支付记录', f'为学员 {student_profile.user.real_name} 添加{payment_type}记录：{amount}元')
    flash('支付记录添加成功', 'success')
    return redirect(url_for('admin_payments'))

@app.route('/admin/logs')
@admin_required
def admin_logs():
    page = request.args.get('page', 1, type=int)
    action_filter = request.args.get('action', '')
    user_filter = request.args.get('user', '')
    date_filter = request.args.get('date', '')

    query = db.session.query(SystemLog, User).outerjoin(
        User, SystemLog.user_id == User.id
    )

    if action_filter:
        query = query.filter(SystemLog.action.contains(action_filter))
    if user_filter:
        query = query.filter(User.username.contains(user_filter))
    if date_filter:
        query = query.filter(db.func.date(SystemLog.created_at) == date_filter)

    logs = query.order_by(SystemLog.created_at.desc()).paginate(
        page=page, per_page=50, error_out=False
    )

    return render_template('admin/logs.html', logs=logs,
                         action_filter=action_filter, user_filter=user_filter, date_filter=date_filter)

@app.route('/admin/profile', methods=['GET', 'POST'])
@admin_required
def admin_profile():
    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_info':
            user.real_name = request.form['real_name']
            user.phone = request.form.get('phone', '')
            user.email = request.form.get('email', '')
            user.gender = request.form.get('gender', '')
            user.age = request.form.get('age', type=int)
            user.updated_at = datetime.utcnow()

            db.session.commit()
            log_action('更新个人信息', '管理员更新个人信息')
            flash('个人信息更新成功', 'success')

        elif action == 'change_password':
            old_password = request.form['old_password']
            new_password = request.form['new_password']
            confirm_password = request.form['confirm_password']

            if user.password != old_password:
                flash('原密码错误', 'error')
            elif new_password != confirm_password:
                flash('两次输入的新密码不一致', 'error')
            elif not validate_password(new_password):
                flash('密码必须8-16位，包含字母、数字、特殊字符', 'error')
            else:
                user.password = new_password
                user.updated_at = datetime.utcnow()
                db.session.commit()
                log_action('修改密码', '管理员修改密码')
                flash('密码修改成功', 'success')

    return render_template('admin/profile.html', user=user)



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        db.session.commit()

    app.run(debug=True)
