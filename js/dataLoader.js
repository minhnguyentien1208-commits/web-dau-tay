(function (root) {
  'use strict';

  var SUBJECTS_INDEX_URL = './data/subjects.json';
  var VALID_OPTION_KEYS = ['A', 'B', 'C', 'D'];
  var subjectBankCache = new Map();

  function isFileProtocol() {
    try {
      return typeof root !== 'undefined' && root.location && root.location.protocol === 'file:';
    } catch (err) {
      return false;
    }
  }

  function resolveRelativePath(relativePath) {
    if (typeof relativePath !== 'string' || relativePath.trim().length === 0) {
      throw new Error('Đường dẫn tệp dữ liệu không hợp lệ.');
    }
    var cleaned = relativePath.trim().replace(/^(\.\/|\/)+/, '');
    return './' + cleaned;
  }

  function buildFetchError(resourceLabel, detail) {
    if (isFileProtocol()) {
      return new Error(
        'Không thể tải ' + resourceLabel + ' khi mở trực tiếp qua giao thức file://. ' +
        'Vui lòng chạy ứng dụng qua một máy chủ web tĩnh (ví dụ: python -m http.server 4173 hoặc npx serve .).'
      );
    }
    var suffix = detail ? ' (' + detail + ')' : '';
    return new Error(
      'Không thể tải ' + resourceLabel + '. Vui lòng kiểm tra tệp dữ liệu hoặc kết nối máy chủ tĩnh' + suffix + '.'
    );
  }

  function fetchJson(url, resourceLabel) {
    var fetchFn = typeof root.fetch === 'function'
      ? root.fetch.bind(root)
      : (typeof fetch === 'function' ? fetch : null);

    if (!fetchFn) {
      return Promise.reject(new Error('Trình duyệt không hỗ trợ Fetch API để tải ' + resourceLabel + '.'));
    }

    return fetchFn(url, { cache: 'no-store' })
      .then(function (response) {
        if (!response || !response.ok) {
          var statusInfo = response ? 'HTTP ' + response.status : 'Phản hồi không hợp lệ';
          throw buildFetchError(resourceLabel, statusInfo);
        }
        return response.json().catch(function () {
          throw new Error('Dữ liệu JSON của ' + resourceLabel + ' không đúng định dạng.');
        });
      }, function (networkError) {
        if (networkError && networkError.message && networkError.message.indexOf('Không thể tải') === 0) {
          throw networkError;
        }
        throw buildFetchError(resourceLabel, networkError && networkError.message ? networkError.message : '');
      });
  }

  function normalizeQuestion(raw, index, subjectCode) {
    if (!raw || typeof raw !== 'object') {
      throw new Error('Câu hỏi thứ ' + (index + 1) + ' của môn ' + subjectCode + ' không hợp lệ.');
    }

    if (typeof raw.question !== 'string' || raw.question.trim().length === 0) {
      throw new Error('Câu hỏi thứ ' + (index + 1) + ' của môn ' + subjectCode + ' thiếu nội dung câu hỏi.');
    }

    if (!raw.options || typeof raw.options !== 'object') {
      throw new Error('Câu hỏi thứ ' + (index + 1) + ' của môn ' + subjectCode + ' thiếu danh sách phương án A-D.');
    }

    var normalizedOptions = {};
    for (var i = 0; i < VALID_OPTION_KEYS.length; i += 1) {
      var key = VALID_OPTION_KEYS[i];
      var optionText = raw.options[key];
      if (typeof optionText !== 'string' || optionText.trim().length === 0) {
        throw new Error(
          'Câu hỏi thứ ' + (index + 1) + ' của môn ' + subjectCode + ' thiếu hoặc rỗng phương án ' + key + '.'
        );
      }
      normalizedOptions[key] = optionText.trim();
    }

    var answer = typeof raw.answer === 'string' ? raw.answer.trim().toUpperCase() : '';
    if (VALID_OPTION_KEYS.indexOf(answer) === -1) {
      throw new Error(
        'Câu hỏi thứ ' + (index + 1) + ' của môn ' + subjectCode + ' có đáp án "' + raw.answer + '" không hợp lệ (chỉ chấp nhận A, B, C, D).'
      );
    }

    var id = typeof raw.id === 'string' && raw.id.trim().length > 0
      ? raw.id.trim()
      : subjectCode + '-' + String(index + 1).padStart(3, '0');

    var topic = 'Kiến thức chung';
    if (typeof raw.topic === 'string' && raw.topic.trim().length > 0) {
      topic = raw.topic.trim();
    } else if (typeof raw.chapter === 'string' && raw.chapter.trim().length > 0) {
      topic = raw.chapter.trim();
    }

    var explanation = typeof raw.explanation === 'string' ? raw.explanation.trim() : '';

    return {
      id: id,
      question: raw.question.trim(),
      options: normalizedOptions,
      answer: answer,
      explanation: explanation,
      topic: topic
    };
  }

  function normalizeStudyMaterials(rawMaterials) {
    if (!Array.isArray(rawMaterials)) {
      return [];
    }
    var list = [];
    for (var i = 0; i < rawMaterials.length; i += 1) {
      var item = rawMaterials[i];
      if (!item || typeof item !== 'object') {
        continue;
      }
      var topic = typeof item.topic === 'string' && item.topic.trim() ? item.topic.trim() : '';
      var title = typeof item.title === 'string' && item.title.trim() ? item.title.trim() : topic;
      if (!topic && !title) {
        continue;
      }
      var sections = [];
      if (Array.isArray(item.sections)) {
        for (var s = 0; s < item.sections.length; s += 1) {
          var sec = item.sections[s];
          if (!sec || typeof sec !== 'object') continue;
          var heading = typeof sec.heading === 'string' ? sec.heading.trim() : '';
          var intro = typeof sec.intro === 'string' ? sec.intro.trim() : '';
          var points = Array.isArray(sec.points)
            ? sec.points.filter(function (pt) { return typeof pt === 'string' && pt.trim().length > 0; }).map(function (pt) { return pt.trim(); })
            : [];
          var note = typeof sec.note === 'string' ? sec.note.trim() : '';
          if (heading || intro || points.length > 0 || note) {
            sections.push({
              heading: heading,
              intro: intro,
              points: points,
              note: note
            });
          }
        }
      }
      var keyPoints = Array.isArray(item.keyPoints)
        ? item.keyPoints.filter(function (kp) { return typeof kp === 'string' && kp.trim().length > 0; }).map(function (kp) { return kp.trim(); })
        : [];
      var refs = [];
      if (Array.isArray(item.referenceFiles)) {
        for (var r = 0; r < item.referenceFiles.length; r += 1) {
          var rf = item.referenceFiles[r];
          if (!rf || typeof rf !== 'object') continue;
          var rName = typeof rf.name === 'string' ? rf.name.trim() : '';
          var rPath = typeof rf.path === 'string' ? rf.path.trim() : '';
          if (rName && rPath) {
            refs.push({
              name: rName,
              path: rPath,
              type: typeof rf.type === 'string' ? rf.type.trim() : ''
            });
          }
        }
      }
      list.push({
        chapterNumber: Number.isFinite(Number(item.chapterNumber)) ? Number(item.chapterNumber) : (i + 1),
        topic: topic || title,
        title: title || topic,
        summary: typeof item.summary === 'string' ? item.summary.trim() : '',
        keyPoints: keyPoints,
        curated: Boolean(item.curated),
        sections: sections,
        referenceFiles: refs
      });
    }
    return list;
  }

  function normalizeSubjectMeta(raw, index) {
    if (!raw || typeof raw !== 'object') {
      throw new Error('Mục môn học thứ ' + (index + 1) + ' trong danh sách không hợp lệ.');
    }
    var code = typeof raw.code === 'string' ? raw.code.trim() : '';
    var name = typeof raw.name === 'string' ? raw.name.trim() : '';
    var description = typeof raw.description === 'string' ? raw.description.trim() : '';
    var dataFile = typeof raw.dataFile === 'string' ? raw.dataFile.trim() : '';

    if (!code || !name || !dataFile) {
      throw new Error('Mục môn học thứ ' + (index + 1) + ' thiếu thông tin bắt buộc (code, name hoặc dataFile).');
    }

    var cached = subjectBankCache.get(code);
    var parsedCount = Number(raw.questionCount);
    var questionCount = cached
      ? cached.questions.length
      : (Number.isFinite(parsedCount) && parsedCount >= 0 ? Math.floor(parsedCount) : 0);

    var parsedChapters = Number(raw.chapterCount);
    var chapterCount = Number.isFinite(parsedChapters) && parsedChapters > 0 ? Math.floor(parsedChapters) : 0;

    return {
      code: code,
      name: name,
      description: description,
      dataFile: dataFile,
      questionCount: questionCount,
      chapterCount: chapterCount,
      hasStudyMaterials: Boolean(raw.hasStudyMaterials)
    };
  }

  function loadSubjects() {
    return fetchJson(SUBJECTS_INDEX_URL, 'danh sách môn học (data/subjects.json)')
      .then(function (data) {
        if (!data || !Array.isArray(data.subjects)) {
          throw new Error('Tệp data/subjects.json thiếu trường mảng "subjects".');
        }
        return data.subjects.map(function (item, idx) {
          return normalizeSubjectMeta(item, idx);
        });
      });
  }

  function loadSubjectQuestions(subjectMeta) {
    if (!subjectMeta || typeof subjectMeta !== 'object' || !subjectMeta.code || !subjectMeta.dataFile) {
      return Promise.reject(new Error('Thông tin môn học không hợp lệ để tải bộ câu hỏi.'));
    }

    var subjectCode = String(subjectMeta.code).trim();
    var cached = subjectBankCache.get(subjectCode);
    if (cached) {
      subjectMeta.questionCount = cached.questions.length;
      return Promise.resolve(cached);
    }

    var url;
    try {
      url = resolveRelativePath(subjectMeta.dataFile);
    } catch (err) {
      return Promise.reject(err);
    }

    var label = 'bộ câu hỏi môn ' + (subjectMeta.name || subjectCode) + ' (' + subjectMeta.dataFile + ')';

    return fetchJson(url, label)
      .then(function (data) {
        if (!data || !Array.isArray(data.questions)) {
          throw new Error('Dữ liệu ' + label + ' thiếu mảng "questions".');
        }

        var normalizedQuestions = data.questions.map(function (q, idx) {
          return normalizeQuestion(q, idx, subjectCode);
        });

        var bank = {
          subjectCode: typeof data.subjectCode === 'string' && data.subjectCode.trim()
            ? data.subjectCode.trim()
            : subjectCode,
          subjectName: typeof data.subjectName === 'string' && data.subjectName.trim()
            ? data.subjectName.trim()
            : (subjectMeta.name || subjectCode),
          studyMaterials: normalizeStudyMaterials(data.studyMaterials),
          questions: normalizedQuestions
        };

        subjectBankCache.set(subjectCode, bank);
        subjectMeta.questionCount = normalizedQuestions.length;
        return bank;
      });
  }

  function getCachedSubjectData(subjectCode) {
    if (typeof subjectCode !== 'string' || subjectCode.trim().length === 0) {
      return null;
    }
    return subjectBankCache.get(subjectCode.trim()) || null;
  }

  var DataLoader = {
    loadSubjects: loadSubjects,
    loadSubjectQuestions: loadSubjectQuestions,
    getCachedSubjectData: getCachedSubjectData
  };

  root.QuizApp = root.QuizApp || {};
  root.QuizApp.DataLoader = DataLoader;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = DataLoader;
  }
})(typeof window !== 'undefined' ? window : globalThis);
