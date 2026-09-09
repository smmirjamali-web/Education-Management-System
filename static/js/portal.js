function roleLabel(role) {
    const map = {
        teacher: 'مربی',
        education_officer: 'مسئول آموزش',
        finance_officer: 'مسئول مالی',
    };
    return map[role] || role;
}

function statusLabel(status) {
    const map = {
        DRAFT: 'پیش‌نویس',
        SUBMITTED: 'ارسال‌شده',
        APPROVED: 'تایید شده',
        REJECTED: 'رد شده',
    };
    return map[status] || status;
}

function statusClass(status) {
    const map = {
        DRAFT: 'bg-gray-100 text-gray-700',
        SUBMITTED: 'bg-amber-100 text-amber-800',
        APPROVED: 'bg-emerald-100 text-emerald-800',
        REJECTED: 'bg-red-100 text-red-800',
    };
    return map[status] || 'bg-gray-100 text-gray-700';
}

function formatDate(iso) {
    if (!iso) return '—';
    return new Date(iso).toLocaleString('fa-IR');
}

function formatMoney(amount) {
    if (amount === null || amount === undefined) return '—';
    return Number(amount).toLocaleString('fa-IR') + ' تومان';
}

function appData() {
    return {
        isLoggedIn: !!localStorage.getItem('access_token'),
        loading: false,
        toast: { show: false, message: '', type: 'success' },
        currentTab: 'dashboard',
        username: '',
        password: '',
        loginError: '',

        userProfile: { username: '', role: '', full_name: '' },

        schools: [],
        terms: [],
        classes: [],
        teachers: [],
        assignments: [],
        sessions: [],
        reports: [],
        hourlyRates: [],
        payrolls: [],
        monthlySummary: null,
        // تاریخچه گزارش در این نسخه پشتیبانی نمی‌شود (اختیاری فاز ۳)
        reportHistory: [],
        selectedReportHistoryId: null,

        schoolForm: { name: '', address: '', postal_code: '' },
        termForm: {
            title: '',
            term_type: 'regular',
            start_date: '',
            end_date: '',
        },
        classForm: {
            title: '',
            school: '',
            academic_term: '',
            session_duration: 90,
        },
        assignmentForm: {
            teacher: '',
            assigned_class: '',
            start_date: '',
            end_date: '',
        },
        sessionForm: {
            assigned_class: '',
            session_number: 1,
            held_at: '',
        },
        reportForm: {
            session: '',
            topics_covered: '',
            homework_assigned: '',
            absent_students_count: 0,
        },
        editReportForm: {
            id: null,
            topics_covered: '',
            homework_assigned: '',
            absent_students_count: 0,
        },
        rejectReason: '',
        rejectingReportId: null,
        hourlyRateForm: {
            teacher: '',
            academic_term: '',
            hourly_rate: '',
        },
        payrollCalcForm: {
            teacher: '',
            year: new Date().getFullYear(),
            month: new Date().getMonth() + 1,
        },
        payrollFilter: {
            year: new Date().getFullYear(),
            month: new Date().getMonth() + 1,
        },
        summaryFilter: {
            year: new Date().getFullYear(),
            month: new Date().getMonth() + 1,
        },
        reportFilter: { status: '', is_late: '' },

        navItems() {
            const role = this.userProfile.role;
            if (role === 'teacher') {
                return [
                    { id: 'dashboard', icon: '📊', label: 'داشبورد' },
                    { id: 'my-classes', icon: '📚', label: 'کلاس‌های من' },
                    { id: 'sessions-reports', icon: '📝', label: 'جلسات و گزارش‌ها' },
                    { id: 'monthly-summary', icon: '📅', label: 'خلاصه ماهانه' },
                    { id: 'my-payroll', icon: '💰', label: 'حقوق من' },
                ];
            }
            if (role === 'finance_officer') {
                return [
                    { id: 'dashboard', icon: '📊', label: 'داشبورد' },
                    { id: 'hourly-rates', icon: '💵', label: 'نرخ حق‌التدریس' },
                    { id: 'payroll', icon: '🧾', label: 'محاسبه حقوق' },
                ];
            }
            return [
                { id: 'dashboard', icon: '📊', label: 'داشبورد' },
                { id: 'schools', icon: '🏫', label: 'مدارس' },
                { id: 'terms', icon: '📆', label: 'ترم‌ها' },
                { id: 'classes', icon: '📚', label: 'کلاس‌ها' },
                { id: 'assignments', icon: '👨‍🏫', label: 'اختصاص مربی' },
                { id: 'sessions', icon: '🕐', label: 'جلسات کلاس' },
                { id: 'reports', icon: '📋', label: 'بررسی گزارش‌ها' },
            ];
        },

        tabTitle() {
            const item = this.navItems().find((n) => n.id === this.currentTab);
            return item ? item.label : 'پورتال';
        },

        async init() {
            if (this.isLoggedIn) {
                await this.fetchUserProfile();
                await this.loadTabData();
            }
        },

        showToast(message, type = 'success') {
            this.toast = { show: true, message, type };
            setTimeout(() => (this.toast.show = false), 3500);
        },

        async api(url, options = {}) {
            const token = localStorage.getItem('access_token');
            const headers = {
                'Content-Type': 'application/json',
                ...(token ? { Authorization: 'Bearer ' + token } : {}),
                ...(options.headers || {}),
            };
            const res = await fetch(url, { ...options, headers });

            // DELETE 204 No Content
            if (res.status === 204) return null;

            let data = null;
            const ct = res.headers.get('content-type') || '';
            if (ct.includes('application/json')) {
                data = await res.json();
            }

            if (res.status === 401) {
                this.logout();
                throw new Error('نشست منقضی شده است. لطفاً دوباره وارد شوید.');
            }
            if (!res.ok) {
                let msg = 'خطا در ارتباط با سرور';
                if (data) {
                    if (typeof data.detail === 'string') msg = data.detail;
                    else if (Array.isArray(data.detail)) msg = data.detail.join(' ');
                    else {
                        const firstKey = Object.keys(data)[0];
                        if (firstKey) {
                            const val = data[firstKey];
                            msg = Array.isArray(val) ? val[0] : String(val);
                        }
                    }
                }
                throw new Error(msg);
            }
            return data;
        },

        async login() {
            this.loginError = '';
            this.loading = true;
            try {
                // URL درست: /api/users/auth/login/
                const data = await this.api('/api/users/auth/login/', {
                    method: 'POST',
                    body: JSON.stringify({
                        username: this.username,
                        password: this.password,
                    }),
                });
                localStorage.setItem('access_token', data.access);
                if (data.refresh) localStorage.setItem('refresh_token', data.refresh);
                this.isLoggedIn = true;
                this.userProfile = {
                    username: data.username,
                    role: data.role,
                    full_name: data.full_name || data.username,
                };
                this.currentTab = 'dashboard';
                await this.fetchUserProfile();
                await this.loadTabData();
                this.showToast('ورود با موفقیت انجام شد');
            } catch (e) {
                this.loginError = e.message || 'نام کاربری یا رمز عبور اشتباه است';
            } finally {
                this.loading = false;
            }
        },

        logout() {
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            this.isLoggedIn = false;
            this.userProfile = {};
            this.username = '';
            this.password = '';
        },

        async fetchUserProfile() {
            try {
                // URL درست: /api/users/auth/me/
                const data = await this.api('/api/users/auth/me/');
                this.userProfile = {
                    username: data.username,
                    role: data.role,
                    full_name: data.first_name
                        ? `${data.first_name} ${data.last_name || ''}`.trim()
                        : data.username,
                    teacher_profile: data.teacher_profile,
                };
            } catch (e) {
                console.error(e);
            }
        },

        async loadTabData() {
            const tab = this.currentTab;
            const role = this.userProfile.role;
            this.loading = true;
            try {
                if (tab === 'dashboard') {
                    if (role === 'education_officer') {
                        await Promise.all([
                            this.fetchSchools(),
                            this.fetchClasses(),
                            this.fetchSessions(),
                            this.fetchReports(),
                        ]);
                    } else if (role === 'teacher') {
                        await Promise.all([
                            this.fetchClasses(),
                            this.fetchReports(),
                        ]);
                    } else if (role === 'finance_officer') {
                        await Promise.all([
                            this.fetchTeachers(),
                            this.fetchHourlyRates(),
                            this.fetchPayrolls(),
                        ]);
                    }
                    return;
                }
                if (role === 'education_officer') {
                    if (['schools', 'classes', 'assignments', 'sessions'].includes(tab)) {
                        await Promise.all([
                            this.fetchSchools(),
                            this.fetchTerms(),
                            this.fetchClasses(),
                            this.fetchTeachers(),
                            this.fetchAssignments(),
                        ]);
                    }
                    if (tab === 'sessions') await this.fetchSessions();
                    if (tab === 'reports') await this.fetchReports();
                }
                if (role === 'teacher') {
                    if (['my-classes', 'sessions-reports'].includes(tab)) {
                        await this.fetchClasses();
                        // مربی جلسات کلاس‌های خودش رو از reports میگیره
                        await this.fetchReports();
                    }
                    if (tab === 'monthly-summary') await this.fetchMonthlySummary();
                    if (tab === 'my-payroll') await this.fetchMyPayroll();
                }
                if (role === 'finance_officer') {
                    if (['hourly-rates', 'payroll'].includes(tab)) {
                        await Promise.all([
                            this.fetchTeachers(),
                            this.fetchTerms(),
                            this.fetchHourlyRates(),
                        ]);
                    }
                    if (tab === 'payroll') await this.fetchPayrolls();
                }
            } catch (e) {
                this.showToast(e.message, 'error');
            } finally {
                this.loading = false;
            }
        },

        async switchTab(tab) {
            this.currentTab = tab;
            await this.loadTabData();
        },

        async fetchSchools() {
            this.schools = await this.api('/api/users/schools/');
        },
        async fetchTerms() {
            this.terms = await this.api('/api/users/terms/');
        },
        async fetchClasses() {
            this.classes = await this.api('/api/users/classes/');
        },
        async fetchTeachers() {
            if (this.userProfile.role === 'teacher') return;
            this.teachers = await this.api('/api/users/teachers/');
        },
        async fetchAssignments() {
            this.assignments = await this.api('/api/users/assignments/');
        },
        async fetchSessions() {
            // فقط education officer به این endpoint دسترسی دارد
            if (this.userProfile.role !== 'education_officer') return;
            this.sessions = await this.api('/api/reports/sessions/');
        },
        async fetchReports() {
            let url = '/api/reports/reports/';
            const params = [];
            if (this.reportFilter.status) params.push(`status=${this.reportFilter.status}`);
            if (this.reportFilter.is_late === 'true') params.push('is_late=true');
            if (this.reportFilter.is_late === 'false') params.push('is_late=false');
            if (params.length) url += '?' + params.join('&');
            const data = await this.api(url);
            // پشتیبانی از هر دو حالت: آرایه مستقیم یا پاجینیت‌شده
            this.reports = Array.isArray(data) ? data : (data.results || []);
        },
        async fetchHourlyRates() {
            this.hourlyRates = await this.api('/api/users/hourly-rates/');
        },

        // URL درست: /api/users/payrolls/ (با s)
        async fetchPayrolls() {
            const { year, month } = this.payrollFilter;
            const data = await this.api(
                `/api/users/payrolls/?year=${year}&month=${month}`
            );
            this.payrolls = Array.isArray(data) ? data : (data.results || []);
        },
        async fetchMyPayroll() {
            // URL درست: /api/users/payrolls/my/
            const data = await this.api('/api/users/payrolls/my/');
            this.payrolls = Array.isArray(data) ? data : (data.results || []);
        },

        // خلاصه ماهانه: از گزارش‌های موجود محاسبه می‌کنیم (endpoint اختیاری نبود)
        async fetchMonthlySummary() {
            const { year, month } = this.summaryFilter;
            try {
                const data = await this.api('/api/reports/reports/');
                const reports = Array.isArray(data) ? data : (data.results || []);
                const approved = reports.filter(r => r.status === 'APPROVED').length;
                const rejected = reports.filter(r => r.status === 'REJECTED').length;
                const submitted = reports.filter(r => r.status === 'SUBMITTED').length;
                const draft = reports.filter(r => r.status === 'DRAFT').length;
                const late = reports.filter(r => r.is_late).length;
                this.monthlySummary = {
                    'تایید شده': approved,
                    'رد شده': rejected,
                    'در انتظار بررسی': submitted,
                    'پیش‌نویس': draft,
                    'گزارش با تاخیر': late,
                    'مجموع گزارش‌ها': reports.length,
                };
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async submitSchool() {
            try {
                await this.api('/api/users/schools/', {
                    method: 'POST',
                    body: JSON.stringify(this.schoolForm),
                });
                this.schoolForm = { name: '', address: '', postal_code: '' };
                await this.fetchSchools();
                this.showToast('مدرسه با موفقیت ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async deleteSchool(id) {
            if (!confirm('آیا از حذف این مدرسه مطمئن هستید؟')) return;
            try {
                await this.api(`/api/users/schools/${id}/`, { method: 'DELETE' });
                await this.fetchSchools();
                this.showToast('مدرسه حذف شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async submitTerm() {
            try {
                await this.api('/api/users/terms/', {
                    method: 'POST',
                    body: JSON.stringify(this.termForm),
                });
                this.termForm = {
                    title: '',
                    term_type: 'regular',
                    start_date: '',
                    end_date: '',
                };
                await this.fetchTerms();
                this.showToast('ترم تحصیلی با موفقیت ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async submitClass() {
            try {
                await this.api('/api/users/classes/', {
                    method: 'POST',
                    body: JSON.stringify({
                        ...this.classForm,
                        school: Number(this.classForm.school),
                        academic_term: Number(this.classForm.academic_term),
                        session_duration: Number(this.classForm.session_duration),
                    }),
                });
                this.classForm = {
                    title: '',
                    school: '',
                    academic_term: '',
                    session_duration: 90,
                };
                await this.fetchClasses();
                this.showToast('کلاس جدید ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async submitAssignment() {
            try {
                const body = {
                    teacher: Number(this.assignmentForm.teacher),
                    assigned_class: Number(this.assignmentForm.assigned_class),
                    start_date: this.assignmentForm.start_date,
                };
                if (this.assignmentForm.end_date) {
                    body.end_date = this.assignmentForm.end_date;
                }
                await this.api('/api/users/assignments/', {
                    method: 'POST',
                    body: JSON.stringify(body),
                });
                this.assignmentForm = {
                    teacher: '',
                    assigned_class: '',
                    start_date: '',
                    end_date: '',
                };
                await this.fetchAssignments();
                this.showToast('مربی با موفقیت به کلاس اختصاص یافت');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async submitSession() {
            try {
                await this.api('/api/reports/sessions/', {
                    method: 'POST',
                    body: JSON.stringify({
                        assigned_class: Number(this.sessionForm.assigned_class),
                        session_number: Number(this.sessionForm.session_number),
                        held_at: new Date(this.sessionForm.held_at).toISOString(),
                    }),
                });
                this.sessionForm = {
                    assigned_class: '',
                    session_number: 1,
                    held_at: '',
                };
                await this.fetchSessions();
                this.showToast('جلسه کلاس ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        sessionHasReport(sessionId) {
            return this.reports.some((r) => r.session === sessionId);
        },

        async submitReport() {
            try {
                await this.api('/api/reports/reports/', {
                    method: 'POST',
                    body: JSON.stringify({
                        session: Number(this.reportForm.session),
                        topics_covered: this.reportForm.topics_covered,
                        homework_assigned: this.reportForm.homework_assigned,
                        absent_students_count: Number(
                            this.reportForm.absent_students_count
                        ),
                    }),
                });
                this.reportForm = {
                    session: '',
                    topics_covered: '',
                    homework_assigned: '',
                    absent_students_count: 0,
                };
                await this.fetchReports();
                this.showToast('گزارش پیش‌نویس ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        openEditReport(report) {
            this.editReportForm = {
                id: report.id,
                topics_covered: report.topics_covered,
                homework_assigned: report.homework_assigned || '',
                absent_students_count: report.absent_students_count,
            };
        },

        async saveEditReport() {
            try {
                await this.api(`/api/reports/reports/${this.editReportForm.id}/`, {
                    method: 'PATCH',
                    body: JSON.stringify({
                        topics_covered: this.editReportForm.topics_covered,
                        homework_assigned: this.editReportForm.homework_assigned,
                        absent_students_count: Number(
                            this.editReportForm.absent_students_count
                        ),
                    }),
                });
                this.editReportForm.id = null;
                await this.fetchReports();
                this.showToast('گزارش به‌روزرسانی شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async submitReportAction(id) {
            try {
                await this.api(`/api/reports/reports/${id}/submit/`, { method: 'POST' });
                await this.fetchReports();
                this.showToast('گزارش نهایی ارسال شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        openRejectModal(id) {
            this.rejectingReportId = id;
            this.rejectReason = '';
        },

        async confirmReject() {
            if (!this.rejectReason.trim()) {
                this.showToast('لطفاً دلیل رد گزارش را وارد کنید', 'error');
                return;
            }
            try {
                await this.api(
                    `/api/reports/reports/${this.rejectingReportId}/reject/`,
                    {
                        method: 'POST',
                        body: JSON.stringify({ rejection_reason: this.rejectReason }),
                    }
                );
                this.rejectingReportId = null;
                await this.fetchReports();
                this.showToast('گزارش رد شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        async approveReport(id) {
            try {
                await this.api(`/api/reports/reports/${id}/approve/`, {
                    method: 'POST',
                });
                await this.fetchReports();
                this.showToast('گزارش با موفقیت تایید شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        // تاریخچه گزارش پیاده‌سازی نشده — پیام مناسب نمایش می‌دهیم
        async loadReportHistory(id) {
            this.showToast('قابلیت تاریخچه در این نسخه پیاده‌سازی نشده است', 'error');
        },

        async submitHourlyRate() {
            try {
                await this.api('/api/users/hourly-rates/', {
                    method: 'POST',
                    body: JSON.stringify({
                        teacher: Number(this.hourlyRateForm.teacher),
                        academic_term: Number(this.hourlyRateForm.academic_term),
                        hourly_rate: this.hourlyRateForm.hourly_rate,
                    }),
                });
                this.hourlyRateForm = {
                    teacher: '',
                    academic_term: '',
                    hourly_rate: '',
                };
                await this.fetchHourlyRates();
                this.showToast('نرخ حق‌التدریس ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        // URL درست: /api/users/payrolls/calculate/
        async calculatePayroll() {
            try {
                await this.api('/api/users/payrolls/calculate/', {
                    method: 'POST',
                    body: JSON.stringify({
                        teacher: Number(this.payrollCalcForm.teacher),
                        year: Number(this.payrollCalcForm.year),
                        month: Number(this.payrollCalcForm.month),
                    }),
                });
                await this.fetchPayrolls();
                this.showToast('حقوق ماهانه با موفقیت محاسبه شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        // URL درست: /api/users/payrolls/{id}/mark-paid/ (خط‌تیره نه underline)
        async markPaid(id) {
            try {
                await this.api(`/api/users/payrolls/${id}/mark-paid/`, {
                    method: 'POST',
                });
                await this.fetchPayrolls();
                this.showToast('وضعیت پرداخت ثبت شد');
            } catch (e) {
                this.showToast(e.message, 'error');
            }
        },

        dashboardStats() {
            const role = this.userProfile.role;
            if (role === 'teacher') {
                return [
                    { label: 'کلاس‌های من', value: this.classes.length },
                    {
                        label: 'گزارش‌های تایید شده',
                        value: this.reports.filter((r) => r.status === 'APPROVED').length,
                    },
                    {
                        label: 'در انتظار بررسی',
                        value: this.reports.filter((r) => r.status === 'SUBMITTED').length,
                    },
                    {
                        label: 'گزارش‌های با تاخیر',
                        value: this.reports.filter((r) => r.is_late).length,
                    },
                ];
            }
            if (role === 'finance_officer') {
                return [
                    { label: 'کل مربیان', value: this.teachers.length },
                    { label: 'نرخ‌های تعریف‌شده', value: this.hourlyRates.length },
                    { label: 'فیش‌های حقوقی', value: this.payrolls.length },
                    {
                        label: 'پرداخت‌شده‌ها',
                        value: this.payrolls.filter((p) => p.is_paid).length,
                    },
                ];
            }
            return [
                { label: 'مدارس', value: this.schools.length },
                { label: 'کلاس‌ها', value: this.classes.length },
                { label: 'جلسات', value: this.sessions.length },
                {
                    label: 'گزارش در انتظار تایید',
                    value: this.reports.filter((r) => r.status === 'SUBMITTED').length,
                },
            ];
        },
    };
}