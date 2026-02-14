const { createApp, ref, computed, onMounted, watch, nextTick } = Vue;

const app = createApp({
    setup() {
        // Reactive State
        const currentTab = ref('dashboard');
        const isDark = ref(false);

        // Data
        const companies = ref([]);
        const alerts = ref([]);
        const news = ref([]);
        const marketIndices = ref({});
        const dashboardData = ref({});

        // Loading states
        const loading = ref({
            companies: false,
            alerts: false,
            news: false,
            companyPrices: false,
            companyNews: false
        });

        // Modal states
        const showAddCompanyModal = ref(false);
        const showCreateAlertModal = ref(false);
        const selectedCompany = ref(null);
        const companyDetailsTab = ref('chart');

        // Form data
        const newCompanySymbol = ref('');
        const searchResults = ref([]);
        const newAlert = ref({
            company_id: '',
            alert_type: 'price_up',
            target_price: '',
            notify_browser: true,
            notify_email: false
        });

        // Company details data
        const companyPrices = ref([]);
        const companyNews = ref([]);
        const currentNewsFilter = ref('all');

        // Computed Properties
        const companiesWithPrices = computed(() => {
            return companies.value.map(company => {
                const latestPrice = company.prices && company.prices.length > 0
                    ? company.prices[company.prices.length - 1]
                    : null;

                const previousPrice = company.prices && company.prices.length > 1
                    ? company.prices[company.prices.length - 2]
                    : null;

                const currentPrice = latestPrice ? latestPrice.close_price : 0;
                const previousClose = previousPrice ? previousPrice.close_price : currentPrice;
                const change = currentPrice - previousClose;
                const changePercent = previousClose !== 0 ? (change / previousClose) * 100 : 0;

                return {
                    ...company,
                    current_price: currentPrice,
                    change: change,
                    change_percent: changePercent,
                    volume: latestPrice ? latestPrice.volume : 0
                };
            });
        });

        const alertsWithCompany = computed(() => {
            return alerts.value.map(alert => {
                const company = companies.value.find(c => c.id === alert.company_id);
                return {
                    ...alert,
                    company_symbol: company ? company.symbol : 'N/A',
                    company_name: company ? company.name : 'N/A'
                };
            });
        });

        const filteredNews = computed(() => {
            if (currentNewsFilter.value === 'saved') {
                return news.value.filter(item => item.is_saved);
            }
            return news.value;
        });

        // Methods
        const toggleTheme = () => {
            isDark.value = !isDark.value;
            const theme = isDark.value ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', theme);
            if (isDark.value) {
                document.documentElement.classList.add('dark');
            } else {
                document.documentElement.classList.remove('dark');
            }
            localStorage.setItem('theme', theme);
        };

        const loadTheme = () => {
            const savedTheme = localStorage.getItem('theme');
            if (savedTheme) {
                isDark.value = savedTheme === 'dark';
            } else {
                isDark.value = window.matchMedia('(prefers-color-scheme: dark)').matches;
            }
            const theme = isDark.value ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', theme);
            if (isDark.value) {
                document.documentElement.classList.add('dark');
            } else {
                document.documentElement.classList.remove('dark');
            }
        };

        const formatPrice = (price) => {
            if (price === null || price === undefined) return '$0.00';
            return `$${parseFloat(price).toFixed(2)}`;
        };

        const formatChange = (change) => {
            if (change === null || change === undefined) return '$0.00';
            const formatted = parseFloat(change).toFixed(2);
            return change >= 0 ? `+$${formatted}` : `-$${Math.abs(formatted)}`;
        };

        const formatPercentage = (percent) => {
            if (percent === null || percent === undefined) return '0.00';
            return parseFloat(percent).toFixed(2);
        };

        const formatVolume = (volume) => {
            if (!volume) return '0';
            if (volume >= 1000000) {
                return (volume / 1000000).toFixed(1) + 'M';
            }
            if (volume >= 1000) {
                return (volume / 1000).toFixed(1) + 'K';
            }
            return volume.toString();
        };

        const formatDate = (dateString) => {
            if (!dateString) return 'N/A';
            const date = new Date(dateString);
            return date.toLocaleDateString('es-ES', {
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        };

        const getChangeClass = (change) => {
            return change >= 0 ? 'success' : 'danger';
        };

        const getAlertTypeClass = (type) => {
            const classes = {
                'price_up': 'badge-success',
                'price_down': 'badge-danger',
                'volume_spike': 'badge-warning'
            };
            return classes[type] || 'badge-secondary';
        };

        const getAlertTypeLabel = (type) => {
            const labels = {
                'price_up': 'Precio Sube',
                'price_down': 'Precio Baja',
                'volume_spike': 'Pico de Volumen'
            };
            return labels[type] || type;
        };

        const getSentimentClass = (sentiment) => {
            const classes = {
                'positive': 'badge-success',
                'negative': 'badge-danger',
                'neutral': 'badge-secondary'
            };
            return classes[sentiment] || 'badge-secondary';
        };

        // API Methods
        const fetchCompanies = async () => {
            loading.value.companies = true;
            try {
                const response = await axios.get('/api/companies');
                companies.value = response.data;

                // Load prices for each company
                for (let company of companies.value) {
                    await fetchCompanyPrices(company.id);
                }
            } catch (error) {
                console.error('Error fetching companies:', error);
            } finally {
                loading.value.companies = false;
            }
        };

        const fetchAlerts = async () => {
            loading.value.alerts = true;
            try {
                const response = await axios.get('/api/alerts');
                alerts.value = response.data;
            } catch (error) {
                console.error('Error fetching alerts:', error);
            } finally {
                loading.value.alerts = false;
            }
        };

        const fetchNews = async () => {
            loading.value.news = true;
            try {
                // Fetch news for all companies
                const allNews = [];
                for (let company of companies.value) {
                    try {
                        const response = await axios.get(`/api/companies/${company.id}/news`);
                        allNews.push(...response.data);
                    } catch (error) {
                        console.error(`Error fetching news for ${company.symbol}:`, error);
                    }
                }
                news.value = allNews.sort((a, b) => new Date(b.published_at) - new Date(a.published_at));
            } catch (error) {
                console.error('Error fetching news:', error);
            } finally {
                loading.value.news = false;
            }
        };

        const fetchDashboardData = async () => {
            try {
                const response = await axios.get('/api/dashboard');
                dashboardData.value = response.data;
                marketIndices.value = response.data.market_indices || {};
            } catch (error) {
                console.error('Error fetching dashboard data:', error);
            }
        };

        const fetchCompanyPrices = async (companyId) => {
            try {
                const response = await axios.get(`/api/companies/${companyId}/prices`);
                const company = companies.value.find(c => c.id === companyId);
                if (company) {
                    company.prices = response.data;
                }
            } catch (error) {
                console.error(`Error fetching prices for company ${companyId}:`, error);
            }
        };

        const fetchCompanyNews = async (companyId) => {
            loading.value.companyNews = true;
            try {
                const response = await axios.get(`/api/companies/${companyId}/news`);
                companyNews.value = response.data;
            } catch (error) {
                console.error(`Error fetching news for company ${companyId}:`, error);
            } finally {
                loading.value.companyNews = false;
            }
        };

        const searchCompany = async () => {
            if (!newCompanySymbol.value) return;

            try {
                const response = await axios.get(`/api/companies/search/${newCompanySymbol.value}`);
                searchResults.value = response.data;
            } catch (error) {
                console.error('Error searching company:', error);
            }
        };

        const selectSearchResult = async (result) => {
            newCompanySymbol.value = result.symbol;
            searchResults.value = [];
            await addCompany();
        };

        const addCompany = async () => {
            if (!newCompanySymbol.value) return;

            try {
                const response = await axios.post('/api/companies', {
                    symbol: newCompanySymbol.value.toUpperCase()
                });

                companies.value.push(response.data);
                showAddCompanyModal.value = false;
                newCompanySymbol.value = '';
                searchResults.value = [];

                // Show success message
                showNotification('Empresa añadida correctamente', 'success');
            } catch (error) {
                console.error('Error adding company:', error);
                showNotification(error.response?.data?.error || 'Error al añadir empresa', 'error');
            }
        };

        const removeCompany = async (companyId) => {
            if (!confirm('¿Estás seguro de que quieres eliminar esta empresa?')) return;

            try {
                await axios.delete(`/api/companies/${companyId}`);
                companies.value = companies.value.filter(c => c.id !== companyId);
                showNotification('Empresa eliminada correctamente', 'success');
            } catch (error) {
                console.error('Error removing company:', error);
                showNotification('Error al eliminar empresa', 'error');
            }
        };

        const createAlert = async () => {
            try {
                const response = await axios.post('/api/alerts', newAlert.value);
                alerts.value.push(response.data);
                showCreateAlertModal.value = false;
                newAlert.value = {
                    company_id: '',
                    alert_type: 'price_up',
                    target_price: '',
                    notify_browser: true,
                    notify_email: false
                };
                showNotification('Alerta creada correctamente', 'success');
            } catch (error) {
                console.error('Error creating alert:', error);
                showNotification('Error al crear alerta', 'error');
            }
        };

        const deleteAlert = async (alertId) => {
            if (!confirm('¿Estás seguro de que quieres eliminar esta alerta?')) return;

            try {
                await axios.delete(`/api/alerts/${alertId}`);
                alerts.value = alerts.value.filter(a => a.id !== alertId);
                showNotification('Alerta eliminada correctamente', 'success');
            } catch (error) {
                console.error('Error deleting alert:', error);
                showNotification('Error al eliminar alerta', 'error');
            }
        };

        const toggleNewsSaved = async (newsItem) => {
            try {
                const response = await axios.put(`/api/news/${newsItem.id}`, {
                    is_saved: !newsItem.is_saved
                });

                // Update in news array
                const index = news.value.findIndex(n => n.id === newsItem.id);
                if (index !== -1) {
                    news.value[index] = response.data;
                }

                showNotification(response.data.is_saved ? 'Noticia guardada' : 'Noticia eliminada', 'success');
            } catch (error) {
                console.error('Error toggling news saved:', error);
                showNotification('Error al guardar noticia', 'error');
            }
        };

        const viewCompanyDetails = async (company) => {
            // Navigate to dedicated company page (chart + news)
            window.location.href = `/company/${company.id}`;
        };

        const renderPriceChart = () => {
            if (!selectedCompany.value || !selectedCompany.value.prices) return;

            const prices = selectedCompany.value.prices;
            const dates = prices.map(p => p.date);
            const closePrices = prices.map(p => p.close_price);
            const volumes = prices.map(p => p.volume);

            const trace1 = {
                x: dates,
                y: closePrices,
                type: 'scatter',
                mode: 'lines',
                name: 'Precio de Cierre',
                line: { color: '#2563eb', width: 2 }
            };

            const trace2 = {
                x: dates,
                y: volumes,
                type: 'bar',
                name: 'Volumen',
                yaxis: 'y2',
                opacity: 0.3,
                marker: { color: '#64748b' }
            };

            const layout = {
                title: `${selectedCompany.value.symbol} - Último año`,
                xaxis: { title: 'Fecha' },
                yaxis: { title: 'Precio ($)', side: 'left' },
                yaxis2: { title: 'Volumen', side: 'right', overlaying: 'y' },
                showlegend: true,
                plot_bgcolor: 'transparent',
                paper_bgcolor: 'transparent',
                font: { color: isDark.value ? '#e2e8f0' : '#1e293b' }
            };

            Plotly.newPlot('priceChart', [trace1, trace2], layout, { responsive: true });
        };

        const showNotification = (message, type = 'info') => {
            // Simple notification system
            const notification = document.createElement('div');
            notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 ${type === 'success' ? 'bg-green-500 text-white' :
                type === 'error' ? 'bg-red-500 text-white' :
                    'bg-blue-500 text-white'
                }`;
            notification.textContent = message;

            document.body.appendChild(notification);

            setTimeout(() => {
                notification.remove();
            }, 3000);
        };

        // Watchers
        watch(currentTab, (newTab) => {
            if (newTab === 'companies') {
                fetchCompanies();
            } else if (newTab === 'alerts') {
                fetchAlerts();
            } else if (newTab === 'news') {
                fetchNews();
            } else if (newTab === 'dashboard') {
                fetchDashboardData();
            }
        });

        watch(selectedCompany, (newCompany) => {
            if (newCompany && companyDetailsTab.value === 'chart') {
                nextTick(() => {
                    renderPriceChart();
                });
            }
        });

        watch(companyDetailsTab, (newTab) => {
            if (newTab === 'chart' && selectedCompany.value) {
                nextTick(() => {
                    renderPriceChart();
                });
            }
        });

        // Lifecycle
        onMounted(() => {
            loadTheme();
            fetchDashboardData();
            fetchCompanies();

            // Auto-refresh dashboard every 30 seconds
            setInterval(() => {
                if (currentTab.value === 'dashboard') {
                    fetchDashboardData();
                }
            }, 30000);

            // Auto-refresh company prices every 60 seconds
            setInterval(() => {
                if (companies.value.length > 0) {
                    companies.value.forEach(company => {
                        fetchCompanyPrices(company.id);
                    });
                }
            }, 60000);
        });

        return {
            // State
            currentTab,
            isDark,
            companies,
            alerts,
            news,
            marketIndices,
            dashboardData,
            loading,
            showAddCompanyModal,
            showCreateAlertModal,
            selectedCompany,
            companyDetailsTab,
            newCompanySymbol,
            searchResults,
            newAlert,
            currentNewsFilter,

            // Computed
            companiesWithPrices,
            alertsWithCompany,
            filteredNews,

            // Methods
            toggleTheme,
            formatPrice,
            formatChange,
            formatPercentage,
            formatVolume,
            formatDate,
            getChangeClass,
            getAlertTypeClass,
            getAlertTypeLabel,
            getSentimentClass,
            searchCompany,
            selectSearchResult,
            addCompany,
            removeCompany,
            createAlert,
            deleteAlert,
            toggleNewsSaved,
            viewCompanyDetails
        };
    }
});

app.mount('#app');