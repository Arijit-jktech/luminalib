import { Book } from '@/types/book';

export const BookCard = ({ book }: { book: Book }) => {
  // Determine color based on overall sentiment
  const sentimentColor = book.sentiment_score > 0 ? 'text-green-600' : 'text-amber-600';
  
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-3">
        <h3 className="font-bold text-lg text-slate-800 leading-tight">{book.title}</h3>
        <span className={`text-xs font-bold px-2 py-1 rounded-full bg-slate-100 ${sentimentColor}`}>
          {Math.round(book.sentiment_score * 100)}% Match
        </span>
      </div>
      
      <p className="text-sm text-slate-500 mb-4 line-clamp-3 italic">
        "{book.summary}"
      </p>
      
      <div className="flex items-center gap-2 mt-auto">
        <div className="h-1 flex-1 bg-slate-100 rounded-full overflow-hidden flex">
          {/* Simple visualization of the sentiment arc */}
          {book.sentiment_arc.map((val, i) => (
            <div 
              key={i} 
              className={`h-full flex-1 ${val > 0.5 ? 'bg-blue-400' : 'bg-slate-300'}`}
            />
          ))}
        </div>
        <span className="text-[10px] uppercase tracking-wider font-semibold text-slate-400">
          Emotional Arc
        </span>
      </div>
    </div>
  );
};