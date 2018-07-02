// ============================================================================
// Globals
// ============================================================================

// var json_url = 'http://127.0.0.1:5000/data/json/20180624.133333.json'; // 25 weblabs
// var json_url = 'http://127.0.0.1:5000/data/json/20180624.133610.json'; // 5o weblabs
var json_url = 'http://127.0.0.1:5000/data/json/20180624.134141.json'; // All weblabs
var html_url = 'http://127.0.0.1:5000/data/html/B075QNGDZL.html';

var json_data = null;
var selected_asin = null;
var selected_weblabs = null;
var selected_color_mode = null;
var table_default = '-';
var heatmap_data = null;
var heatmap_data_min_max = null;
var feature_metrics_data = null;
var datatable_feature = null;
var datatable_page = null;
var datatable_modal_feature = null;
var rainbow = new Rainbow();

var feature_blacklist = [
    'twisterJsInitializer',
    'tellAFriendBox',
    'imageBlockVariations',
    'dpFastTrack'
];

// ============================================================================
// Functions
// ============================================================================

// populate_asin_selector -----------------------------------------------------
function populate_asin_selector() {
    var element = document.getElementById("asin-dropdown");

    for (var asin in json_data) {
        var option = document.createElement("option");
        option.text = asin;
        element.add(option);
    }
}

// populate_weblab_selector ---------------------------------------------------
function populate_weblab_selector() {
    var element = document.getElementById("weblab-dropdown");
    var asin = $('#asin-dropdown').val()[0];
    var weblab_list = new Set();

    // Clear options from selector
    $('#weblab-dropdown').children().remove().end().append('<option value="">Select one or more weblabs</option>');
    $('#weblab-dropdown').dropdown('clear');

    // Build weblab set
    for (var feature in json_data[asin]) {
        for (var weblab in json_data[asin][feature]) {
            weblab_list.add(weblab);
        }
    }

    // Populate selector
    for (let weblab of weblab_list) {
        var option = document.createElement("option");
        option.text = weblab;
        element.add(option);
    }
}

// injectHTML -----------------------------------------------------------------
function injectHTML() {
    $.get('http://127.0.0.1:5000/data/html/' + $("#asin-dropdown").val()[0] + '.html', function(data) {
        $('#main-heatmap-content').html(data);
    });
}

// execute --------------------------------------------------------------------
function execute() {
    build_metrics();
    setHeatmap();
    setPageMetrics();
    setFeatureMetrics();
    registerHeatmapMousover();
    registerHeatmapContextmenu();
}

// build_metrics --------------------------------------------------------------
function build_metrics() {
    heatmap_data = {};
    feature_metrics_data = [];
    heatmap_data_min_max = {
        'count': {
            'min': null,
            'max': 0
        },
        'distance': {
            'min': null,
            'max': 0
        },
        'ratio': {
            'min': null,
            'max': 0
        },
    };
    $.each(json_data[selected_asin], function(feature, feature_data) {
        if (feature_blacklist.indexOf(feature) == -1) {
            $.each(json_data[selected_asin][feature], function(weblab, data) {
                if (selected_weblabs.indexOf(weblab) != -1 || selected_weblabs[0] == '') {
                    // var control = table_default;
                    // var treatment = table_default;
                    var levenshtein_distance = table_default;
                    var levenshtein_ratio = table_default;

                    if ("data" in data) {
                        control = data['data']['C'];
                        treatment = data['data']['T1'];
                    }
                    if ("metrics" in data) {
                        levenshtein_distance = data['metrics']['distance'];
                        levenshtein_ratio = data['metrics']['ratio'];
                        // Add feature_metrics data
                        feature_metrics_data.push({
                            'feature': feature,
                            'weblab': weblab,
                            'levenshtein_distance': levenshtein_distance,
                            'levenshtein_ratio': levenshtein_ratio,
                            // 'control': control,
                            // 'treatment': treatment
                        });
                        // Add heatmap data for feature if it doesnt exist
                        if (!(feature in heatmap_data)) {
                            heatmap_data[feature] = {
                                'count': {
                                    'total': 0,
                                    'percentile': 0
                                },
                                'weblabs': [],
                                'metrics': {
                                    'distance': {
                                        'total': 0,
                                        'average': 0,
                                        'percentile': 0
                                    },
                                    'ratio': {
                                        'total': 0,
                                        'average': 0,
                                        'percentile': 0
                                    },
                                },
                            };
                        }
                        // Add heatmap data
                        heatmap_data[feature]['count']['total'] += 1;
                        heatmap_data[feature]['weblabs'].push(weblab);
                        heatmap_data[feature]['metrics']['distance']['total'] += levenshtein_distance;
                        heatmap_data[feature]['metrics']['ratio']['total'] += levenshtein_ratio;

                    }
                }
            });
        }
    });

    // Compute summary metrics for heatmap data
    $.each(heatmap_data, function(feature, feature_data) {
        if (heatmap_data[feature]['count']['total'] > 0) {
            heatmap_data[feature]['metrics']['distance']['average'] = heatmap_data[feature]['metrics']['distance']['total'] / heatmap_data[feature]['count']['total'];
            heatmap_data[feature]['metrics']['ratio']['average'] = heatmap_data[feature]['metrics']['ratio']['total'] / heatmap_data[feature]['count']['total'];
        }
        // Min
        if (heatmap_data_min_max['count']['min'] == null || heatmap_data[feature]['count']['total'] < heatmap_data_min_max['count']['min']) {
            heatmap_data_min_max['count']['min'] = heatmap_data[feature]['count']['total'];
        }
        if (heatmap_data_min_max['distance']['min'] == null || heatmap_data[feature]['metrics']['distance']['average'] < heatmap_data_min_max['distance']['min']) {
            heatmap_data_min_max['distance']['min'] = heatmap_data[feature]['metrics']['distance']['average'];
        }
        if (heatmap_data_min_max['ratio']['min'] == null || heatmap_data[feature]['metrics']['ratio']['average'] < heatmap_data_min_max['ratio']['min']) {
            heatmap_data_min_max['ratio']['min'] = heatmap_data[feature]['metrics']['ratio']['average'];
        }
        // Max
        if (heatmap_data[feature]['count']['total'] > heatmap_data_min_max['count']['max']) {
            heatmap_data_min_max['count']['max'] = heatmap_data[feature]['count']['total'];
        }
        if (heatmap_data[feature]['metrics']['distance']['average'] > heatmap_data_min_max['distance']['max']) {
            heatmap_data_min_max['distance']['max'] = heatmap_data[feature]['metrics']['distance']['average'];
        }
        if (heatmap_data[feature]['metrics']['ratio']['average'] > heatmap_data_min_max['ratio']['max']) {
            heatmap_data_min_max['ratio']['max'] = heatmap_data[feature]['metrics']['ratio']['average'];
        }

    });

    // Compute min_max percentile metrics for heatmap data
    $.each(heatmap_data, function(feature, feature_data) {
        if (heatmap_data[feature]['count']['total'] < 1) {
            heatmap_data[feature]['count']['percentile'] = 100;
        } else {
            heatmap_data[feature]['count']['percentile'] = (heatmap_data[feature]['count']['total'] - heatmap_data_min_max['count']['min']) / (heatmap_data_min_max['count']['max'] - heatmap_data_min_max['count']['min']) * 100;
        }
        heatmap_data[feature]['metrics']['distance']['percentile'] = (heatmap_data[feature]['metrics']['distance']['average'] - heatmap_data_min_max['distance']['min']) / (heatmap_data_min_max['distance']['max'] - heatmap_data_min_max['distance']['min']) * 100;
        heatmap_data[feature]['metrics']['ratio']['percentile'] = (heatmap_data[feature]['metrics']['ratio']['average'] - heatmap_data_min_max['ratio']['min']) / (heatmap_data_min_max['ratio']['max'] - heatmap_data_min_max['ratio']['min']) * 100;

    });

    console.log('heatmap_data', heatmap_data);
    console.log('heatmap_data_min_max', heatmap_data_min_max);
    console.log('feature_metrics_data', feature_metrics_data);
}

// setHeatmap -----------------------------------------------------------------
function setHeatmap() {
    $.each(heatmap_data, function(feature, feature_data) {
        // Colorize HTML
        var color_method = null;

        if (selected_color_mode == 'count') {
            color_method = heatmap_data[feature]['count']['percentile'];
        } else if (selected_color_mode == 'distance') {
            color_method = heatmap_data[feature]['metrics']['distance']['percentile'];
        } else if (selected_color_mode == 'ratio') {
            color_method = heatmap_data[feature]['metrics']['ratio']['percentile'];
        }
        var color = '#' + rainbow.colourAt(color_method);

        $("[data-feature-name=" + feature + "]").css('background-color', color);
        $("[data-feature-name=" + feature + "]").css('border-color', 'red');
        $("[data-feature-name=" + feature + "]").css('border-radius', '5px');
        $("[data-feature-name=" + feature + "]").css('border-style', 'solid');
        $("[data-feature-name=" + feature + "]").css('border-width', 'medium');

        // Add tooltips
        // TODO
    });

}

// setPageMetrics -------------------------------------------------------------
function setPageMetrics() {
    var table_body = '';

    $.each(heatmap_data, function(feature, data) {
        var table_row =
            '<tr><td>' +
            feature + '</td><td>' +
            heatmap_data[feature]['count']['total'] + '</td><td>' +
            heatmap_data[feature]['count']['percentile'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['distance']['average'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['distance']['percentile'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['ratio']['average'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['ratio']['percentile'].toFixed(2) +
            '</td></tr>';
        table_body += table_row;
    });

    $('#main-page-metrics-content-table-body').html(table_body);

    // Define datatable
    datatable_page = $('#main-page-metrics-content-table').DataTable({
        autoWidth: false,
        deferRender: true,
        processing: true,
    });
}

// setFeatureMetrics ----------------------------------------------------------
function setFeatureMetrics() {
    var table_body = '';

    $.each(feature_metrics_data, function(k, v) {
        var table_row =
            '<tr><td>' +
            v['feature'] + '</td><td>' +
            v['weblab'] + '</td><td>' +
            v['levenshtein_distance'] + '</td><td>' +
            v['levenshtein_ratio'].toFixed(2) + '</td><td>' +
            '<div class="ui mini button icon feature-diff-viewer" id="feature-diff-viewer--' + v['feature'] + '--' + v['weblab'] + '">View Diff</div>' +
            '</td></tr>';
        table_body += table_row;
    });

    $('#main-feature-metrics-content-table-body').html(table_body);

    // Define datatable
    datatable_feature = $('#main-feature-metrics-content-table').DataTable({
        autoWidth: false,
        deferRender: true,
        processing: true,
    });

    // Define diff viewer click event
    registerFeatureDiffViewClick();

    // Register listener for diff viewer click every time pagination occurs
    $('#main-feature-metrics-content-table').on('order.dt', function() {setTimeout(registerFeatureDiffViewClick, 1000);});
    $('#main-feature-metrics-content-table').on('page.dt', function() {setTimeout(registerFeatureDiffViewClick, 1000);});
    $('#main-feature-metrics-content-table').on('search.dt', function() {setTimeout(registerFeatureDiffViewClick, 1000);});
};

// ============================================================================
// Listeners
// ============================================================================

// registerHeatmapMousover --------------------------------------------------
function registerHeatmapMousover() {
    $(".feature").mouseover(function() {
        var html_content = '';
        var feature = $(this).attr('data-feature-name');
        html_content += '<table>'
        html_content += '<tr><td>Feature</td><td>' + feature + '</td></tr>'
        if (feature in heatmap_data) {
            html_content += '<tr><td>Count</td><td>' + heatmap_data[feature]['count']['total'] + '</td></tr>';
            html_content += '<tr><td>Distance</td><td>' + heatmap_data[feature]['metrics']['distance']['average'].toFixed(2) + '</td></tr>';
            html_content += '<tr><td>Ratio</td><td>' + heatmap_data[feature]['metrics']['ratio']['average'].toFixed(2) + '</td></tr>';
        }
        html_content += '</table>';
        $('#main-heatmap-inspector-content').html(html_content);
    });
}

// registerHeatmapContextmenu -----------------------------------------------
function registerHeatmapContextmenu() {
    //$(".feature").contextmenu(function() {
    $(".feature").click(function() {
        var modal_output_header = '';
        var modal_output_content_page_metrics = '';
        var modal_output_content_feature_metrics = '';
        var feature = $(this).attr('data-feature-name')

        // Header
        modal_output_header = '[Feature] ' + feature;
        $('#heatmap-modal-header').html(modal_output_header);

        // Page Metrics
        var modal_output_content_page_metrics =
            '<tr><td>' +
            heatmap_data[feature]['count']['total'] + '</td><td>' +
            heatmap_data[feature]['count']['percentile'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['distance']['average'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['distance']['percentile'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['ratio']['average'].toFixed(2) + '</td><td>' +
            heatmap_data[feature]['metrics']['ratio']['percentile'].toFixed(2) +
            '</td></tr>';
        $('#heatmap-modal-content-page-metrics-content-table-body').html(modal_output_content_page_metrics);

        // Feature Metrics
        $.each(feature_metrics_data, function(k, v) {
            if (v['feature'] == feature) {
                var table_row =
                    '<tr><td>' +
                    v['weblab'] + '</td><td>' +
                    v['levenshtein_distance'] + '</td><td>' +
                    v['levenshtein_ratio'].toFixed(2) + '</td><td>' +
                    '<div class="ui mini button icon feature-diff-viewer" id="feature-diff-viewer--' + v['feature'] + '--' + v['weblab'] + '">View Diff</div>' +
                    '</td></tr>';
                modal_output_content_feature_metrics += table_row;
            }
        });

        if (datatable_modal_feature != null) {
            datatable_modal_feature.destroy();
        }
        $('#heatmap-modal-content-feature-metrics-content-table-body').html(modal_output_content_feature_metrics);

        // Define datatable for feature metrics
        datatable_modal_feature = $('#heatmap-modal-content-feature-metrics-content-table').DataTable({
            autoWidth: false,
            deferRender: true,
            processing: true,
        });

        // Define diff viewer click event
        registerFeatureDiffViewClick();

        // Register listener for diff viewer click every time pagination occurs
        $('#heatmap-modal-content-feature-metrics-content-table').on('order.dt', function() {setTimeout(registerFeatureDiffViewClick, 1000);});
        $('#heatmap-modal-content-feature-metrics-content-table').on('page.dt', function() {setTimeout(registerFeatureDiffViewClick, 1000);});
        $('#heatmap-modal-content-feature-metrics-content-table').on('search.dt', function() {setTimeout(registerFeatureDiffViewClick, 1000);});

        $('#heatmap-modal').modal('show');
    });
}

// registerFeatureDiffViewClick() ---------------------------------------------
function registerFeatureDiffViewClick() {
    $(".feature-diff-viewer").click(function() {
        var control = html_beautify(json_data[selected_asin][$(this).attr('id').split('--')[1]][$(this).attr('id').split('--')[2]]["data"]["C"]);
        var treatment = html_beautify(json_data[selected_asin][$(this).attr('id').split('--')[1]][$(this).attr('id').split('--')[2]]["data"]["T1"]);
        var control_split = control.split('\n');
        var treatment_split = treatment.split('\n');

        $.each(control_split, function(data) {
            control_split[data] += "\n";
        });
        $.each(treatment_split, function(data) {
            treatment_split[data] += "\n";
        });

        var diff_json = difflib.unifiedDiff(control_split, treatment_split, {
            fromfile: 'Control',
            tofile: 'Treatment'
        });
        var diff_string = diff_json.join('');
        var diff_output = Diff2Html.getPrettyHtml(diff_string, {
            inputFormat: 'diff',
            showFiles: false,
            matching: 'lines'
        });

        $('#feature-diff-viewer-modal-header').html('[Feature] ' + $(this).attr('id').split('--')[1] + ' [Weblab] ' + $(this).attr('id').split('--')[2]);
        $('#feature-diff-viewer-modal-content').html(diff_output);
        $('#feature-diff-viewer-modal').modal('show');
    });
}

// #menu-home.click() ---------------------------------------------------------
$("#menu-page-home").click(function() {
    $('#main-home').css("display", "block");
    $('#main-heatmap').css("display", "none");
    $('#main-page-metrics').css("display", "none");
    $('#main-feature-metrics').css("display", "none");
});

// #menu-heatmap.click() ------------------------------------------------------
$("#menu-heatmap").click(function() {
    $('#main-home').css("display", "none");
    $('#main-heatmap').css("display", "block");
    $('#main-page-metrics').css("display", "none");
    $('#main-feature-metrics').css("display", "none");
});

// menu-page-metrics.click() --------------------------------------------------
$("#menu-page-metrics").click(function() {
    $('#main-home').css("display", "none");
    $('#main-heatmap').css("display", "none");
    $('#main-page-metrics').css("display", "block");
    $('#main-feature-metrics').css("display", "none");
});

// menu-feature-metrics.click() -----------------------------------------------
$("#menu-feature-metrics").click(function() {
    $('#main-home').css("display", "none");
    $('#main-heatmap').css("display", "none");
    $('#main-page-metrics').css("display", "none");
    $('#main-feature-metrics').css("display", "block");
});

// asin-dropdown.change() -----------------------------------------------------
$("#asin-dropdown").change(function() {
    populate_weblab_selector();
});

// weblab-clear-all.click() ---------------------------------------------------
$("#weblab-clear-all").click(function() {
    $('#weblab-dropdown').dropdown('clear');
    selected_weblabs = null;
});

// weblab-select-all.click() --------------------------------------------------
$("#weblab-select-all").click(function() {
    var options = $('#weblab-dropdown > option').toArray().map((obj) => obj.value);
    $('#weblab-dropdown').dropdown('set exactly', options);
});

// feature-diff-viewer-modal-button-close.click() --------------------------------------------------
$("#feature-diff-viewer-modal-button-close").click(function() {
    $('#feature-diff-viewer-modal').modal('hide');
});

// heatmap-modal-button-close.click() --------------------------------------------------
$("#heatmap-modal-button-close").click(function() {
    $('#heatmap-modal').modal('hide');
});

// submit.click() -------------------------------------------------------------
$("#submit").click(function() {
    // Check if asin selected
    if ($("#asin-dropdown").val().length == 0) {
        $("#asin-dropdown").parent().addClass('error');
        return;
    } else {
        $("#asin-dropdown").parent().removeClass('error');
        selected_asin = $("#asin-dropdown").val()[0];
    }

    // Check if weblab selected
    if ($("#weblab-dropdown").val().length == 0 || ($("#weblab-dropdown").val().length == 1 && $("#weblab-dropdown").val()[0] == '')) {
        $("#weblab-dropdown").parent().addClass('error');
        return;
    } else {
        $("#weblab-dropdown").parent().removeClass('error');
        //selected_asin = $("#asin-dropdown").val()[0];
        selected_weblabs = $("#weblab-dropdown").val();
    }

    // Check if color mode selected
    if ($("#color-mode-dropdown").val().length == 0) {
        $("#color-mode-dropdown").parent().addClass('error');
        return;
    } else {
        $("#color-mode-dropdown").parent().removeClass('error');
        selected_color_mode = $("#color-mode-dropdown").val()[0];
    }

    // Close sidebar
    $('.menu.sidebar')
        .sidebar('setting', 'transition', 'overlay')
        .sidebar('toggle');

    // Show menu items
    $("#menu-heatmap").css("display", "flex");
    $("#menu-page-metrics").css("display", "flex");
    $("#menu-feature-metrics").css("display", "flex");

    // Show main contents
    $('#main-home').css("display", "none");
    $('#main-page-metrics').css("display", "block");
    $('#main-feature-metrics').css("display", "none");
    $('#main-heatmap').css("display", "none");

    // Inject HTML
    injectHTML();

    // Execute with delay to allow HTML to be injected
    setTimeout(execute, 2500);
});

// ============================================================================
// Document ready
// ============================================================================

$(document).ready(function() {
    $('#menu-sidebar-toggle')
        .click(function() {
            $('.menu.sidebar')
                .sidebar('setting', 'transition', 'overlay')
                .sidebar('toggle');
        });

    $('.ui.accordion')
        .accordion();

    $('#asin-dropdown')
        .dropdown({
            useLabels: true,
            maxSelections: 1
        });

    $('#weblab-dropdown')
        .dropdown({
            useLabels: false,
            //maxSelections: 1
        });

    $('#color-mode-dropdown')
        .dropdown({
            useLabels: true,
            maxSelections: 1
        });

    // Rainbow
    // https://htmlcolorcodes.com/color-names/
    //rainbow.setSpectrum('LIGHTGREEN', 'DARKGREEN', 'SLATEBLUE', 'DARKSLATEBLUE', 'ORCHID', 'DARKMAGENTA', 'LIGHTYELLOW', 'GOLD', 'LIGHTSALMON', 'DARKORANGE', 'INDIANRED', 'CRIMSON', 'DARKRED');
    rainbow.setSpectrum('LIGHTGREEN', 'GREEN', 'DARKGREEN', 'LIGHTYELLOW', 'YELLOW', 'GOLD', 'LIGHTSALMON', 'ORANGE', 'ORANGERED', 'LIGHTCORAL', 'RED', 'DARKRED');
    rainbow.setNumberRange(1, 100);

    // Get JSON Data
    $.getJSON(json_url, function(data) {
        console.log('JSON data loaded');
        json_data = data;
        $("#submit").removeAttr("disabled");
        populate_asin_selector();
    });

    //Show menu items
    //$('#menu-heatmap').css("display", "flex");
    //$('#menu-page-metrics').css("display", "flex");
    //$('#menu-feature-metrics').css("display", "flex");

});
